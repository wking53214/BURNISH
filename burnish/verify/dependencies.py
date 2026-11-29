"""Dependency version claims: what a README says about the version of a package the program depends on.

A claim names a package and a version and says one of two things about it:

  * exact: "Pinned to requests==2.31.0", "Pinned to requests 2.31.0", "requests is pinned to 2.31.0",
  * minimum: "Requires requests 2.31 or newer", "Needs requests>=2.31", "Depends on requests 2.31" (a version after
    "requires" is a floor).

The claim must be about the whole program: the subject is empty ("Requires requests 2.31"), the project's name or a word
such as "the tool". A pronoun alone ("It requires requests 2.31"), another subject ("The finish command requires ...") or
any other shape is not read: the sentence stays on the census. A sentence naming a package with no version ("Requires
numpy") is the `requires` kind, read by `burnish.verify.evidence`; this module does not read it.

The evidence is what pyproject.toml declares, and what each source may do (the owner's choice A, Nov 28: support only):

  * a declared requirement that allows the version, with a pin or a floor equal to it, supports the claim;
  * a declared range that rules the claim out (the README pins a version the range excludes, or asks for a floor above
    every allowed version) contradicts it: pip would refuse that version. This is direct evidence;
  * a range that allows the version but is not a pin, a floor below the claimed one, a package declared only as an
    optional dependency, a requirement with an environment marker or a form this reader does not take (a URL, `~=`, `===`,
    a wildcard), or a package the code imports and pyproject.toml does not declare, leaves the claim
    EVIDENCE_INSUFFICIENT;
  * a package that pyproject.toml neither declares nor the code imports is not judged at all. A claim about it could be a
    system tool ("git 2.30") and nothing here can show it false. The sentence stays on the census.

Not claims, and never read: history, dated statements, wishes and rules, quotations, reported speech, questions,
conditions, headings, table cells, blockquotes, denials, scoped claims ("for plots"), alternatives ("requests or httpx").

WHAT IT DOES NOT OWN
    Installing anything. A requirements file, a constraints file and a lock file may pin a version a range allows, and a
    system package manager may provide one: none is read, and each verdict says so.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from ..provenance import Basis, Provenance, Source
from .drift import _dependency_name, _dependency_strings, _distribution_of, _imported, _line_of, _optional_strings, _project
from .identify import _HISTORY, _QUOTED, _REPORTED, _WISH, _YEAR, _clauses
from .sentences import Piece
from .verdict import State, Verdict

__all__ = ["DependencyClaim", "DependencyEvidence", "dependency_claims", "read_dependencies", "judge_dependency", "METHOD"]

Version = tuple[int, ...]


@dataclass(frozen=True)
class DependencyClaim:
    """One claim about the version of a package, in normal form."""

    words: str  # the README's own words (the clause)
    line: int
    package: str  # as the README wrote it
    kind: str  # "exact" or "minimum"
    version: Version
    written: str  # the version as the README wrote it

    @property
    def name(self) -> str:
        return _normal(self.package)

    @property
    def normal(self) -> str:
        return f"{self.package} {'pinned to' if self.kind == 'exact' else 'at least'} {self.written}"


def _normal(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


# ---------------------------------------------------------------- identification

_NAME = r"[A-Za-z][A-Za-z0-9._-]*"
_VERSION = r"v?(?P<ver>\d+(?:\.\d+)*)"
_UP = r"(?P<up>\+|\s+or\s+(?:newer|later|higher|above|greater)|\s+and\s+(?:above|up|newer|later))"
_ITEM = rf"(?P<name>{_NAME})(?:\s*(?P<op>==|>=)\s*|\s+){_VERSION}{_UP}?"
_PLAIN = re.sub(r"\(\?P<\w+>", "(?:", _ITEM)  # the same item with no group names, so it may repeat in one pattern
_ITEMS = re.compile(rf"^{_PLAIN}(?:(?:,\s*(?:and\s+)?|\s+and\s+){_PLAIN})*[.!]?$", re.I)
_EACH = re.compile(_ITEM, re.I)
_REQUIRES = re.compile(r"\b(?:requires?|needs?|depends?\s+on|relies\s+on)\s+(?P<list>.+)$", re.I)
_PINNED = re.compile(r"\bpinned\s+(?:to|at)\s+(?P<list>.+)$", re.I)
_NAMED_PIN = re.compile(rf"^(?P<name>{_NAME})\s+(?:is|are)\s+pinned\s+(?:to|at)\s+{_VERSION}[.!]?$", re.I)
_WORD = re.compile(r"[A-Za-z0-9_'’.+-]+")
_NEGATOR = frozenset({"not", "never", "no", "nor", "without", "cannot", "can't", "isn't", "aren't", "doesn't", "don't",
                      "can’t", "isn’t", "aren’t", "doesn’t", "don’t"})
_CONDITION = frozenset({"if", "unless", "whether", "suppose", "assuming", "when", "whenever"})
_SCOPED = frozenset({"except", "excluding", "besides", "apart", "other", "for", "only", "optionally", "optional", "extra"})
#: Words that may stand in a subject about the whole program, beside the project's name. A pronoun is not one of them.
_SUBJECT = frozenset({"the", "this", "tool", "cli", "program", "package", "library", "app", "application", "project",
                      "code", "install", "installation"})
#: What is never a dependency name here: the language and its installer have their own checks or none.
_NOT_A_PACKAGE = frozenset({"python", "pip", "python3", "cpython"})


def dependency_claims(piece: Piece, project: str) -> list[DependencyClaim]:
    """The dependency version claims `piece` makes about the whole program. Headings, table cells and blockquotes make none."""
    if piece.heading or piece.table or piece.blockquote or piece.text.rstrip().endswith("?"):
        return []
    out: list[DependencyClaim] = []
    for clause in _clauses(piece.text):
        text = _QUOTED.sub(" ", clause).strip()
        words = [w.lower().strip(".,") for w in _WORD.findall(text)]
        if any(w in _HISTORY or w in _WISH or w in _REPORTED or w in _CONDITION or w in _NEGATOR or w in _SCOPED
               or _YEAR.match(w) for w in words):
            continue
        out += _read(text, piece.line, project.lower())
    return out


def _read(text: str, line: int, project: str) -> list[DependencyClaim]:
    named = _NAMED_PIN.match(text)
    if named:
        return _claims(text, line, [(named.group("name"), "==", named.group("ver"), None)], "exact")
    for pattern, kind in ((_PINNED, "exact"), (_REQUIRES, "minimum")):
        found = pattern.search(text)
        if found is None:
            continue
        subject = [w.lower().strip(".,") for w in _WORD.findall(text[: found.start()])]
        if any(w not in _SUBJECT and w != project for w in subject):
            return []  # another subject, or only a pronoun
        listed = found.group("list").strip()
        if not _ITEMS.match(listed):
            return []  # a shape this reader does not take, or alternatives ("requests 2.0 or httpx 1.0")
        items = [(m.group("name"), m.group("op"), m.group("ver"), m.group("up")) for m in _EACH.finditer(listed)]
        return _claims(text, line, items, kind)
    return []


def _claims(text: str, line: int, items: list[tuple[str, Optional[str], str, Optional[str]]], kind: str) -> list[DependencyClaim]:
    out = []
    for name, op, ver, up in items:
        if name.lower() in _NOT_A_PACKAGE:
            continue
        how = kind
        if kind == "exact" and (op == ">=" or up):
            continue  # "pinned to requests>=2" says a range, not a pin
        if kind == "minimum" and op == "==":
            how = "exact"
        out.append(DependencyClaim(text[:120], line, name, how, _version(ver), ver))
    return out


# ---------------------------------------------------------------- evidence

_SPEC = re.compile(r"^\s*(?P<op>===|==|>=|<=|!=|~=|>|<)\s*(?P<ver>\d+(?:\.\d+)*)\s*$")


@dataclass(frozen=True)
class Requirement:
    """One requirement string of pyproject.toml, read as far as this module takes it."""

    text: str
    line: int
    where: str  # "" for a runtime dependency, else "extra NAME" or "group NAME"
    specs: tuple[tuple[str, Version], ...]
    marker: bool
    opaque: bool  # a URL, `~=`, `===`, a wildcard or a version this reader does not parse
    url: bool = False  # declared by a URL ("name @ git+https://..."), not a version


@dataclass
class DependencyEvidence:
    """What pyproject.toml declares and what the code imports, by normal distribution name."""

    readable: bool = False
    declared: dict[str, list[Requirement]] = field(default_factory=dict)
    imported: dict[str, Source] = field(default_factory=dict)

    def knows(self, name: str) -> bool:
        """True when the package is one this module judges. A package declared by a URL (a git pin) is not: the git-pin
        reader of `burnish.verify.drift` owns it."""
        if any(r.url for r in self.declared.get(name, [])):
            return False
        return name in self.declared or name in self.imported


def read_dependencies(root: Path) -> DependencyEvidence:
    """Read the requirements of pyproject.toml and the third-party modules the target's code imports."""
    evidence = DependencyEvidence()
    found = _project(Path(root))
    if found is None:
        return evidence
    data, raw = found
    evidence.readable = True
    pairs = [("", spec) for spec in _dependency_strings(data)] + _optional_strings(data)
    for where, spec in pairs:
        name = _dependency_name(spec)
        if name:
            evidence.declared.setdefault(name, []).append(_requirement(spec, where, _line_of(raw, spec)))
    known = set(evidence.declared)
    imports = _imported(Path(root))
    for table in ("hard", "deferred", "guarded"):
        for module in getattr(imports, table):
            dist = _distribution_of(module, known)
            path, at = imports.at[table][module]
            evidence.imported.setdefault(dist, Source(path, at, f"imports {module}"))
    return evidence


def _requirement(spec: str, where: str, line: int) -> Requirement:
    body, marker, _ = spec.partition(";")
    body = re.sub(r"^\s*[A-Za-z0-9][A-Za-z0-9_.-]*\s*(?:\[[^\]]*\])?", "", body)
    specs: list[tuple[str, Version]] = []
    opaque = "@" in body
    for part in (p for p in body.split(",") if p.strip()):
        found = _SPEC.match(part)
        if found is None or found.group("op") in ("===", "~="):
            opaque = True
        else:
            specs.append((found.group("op"), _version(found.group("ver"))))
    return Requirement(spec, line, where, tuple(specs), bool(marker.strip()), opaque, "@" in body)


def _version(text: str) -> Version:
    parts = [int(p) for p in text.split(".")]
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def _allows(specs: tuple[tuple[str, Version], ...], version: Version) -> bool:
    checks = {"==": lambda a, b: a == b, "!=": lambda a, b: a != b, ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b,
              ">": lambda a, b: a > b, "<": lambda a, b: a < b}
    return all(checks[op](version, bound) for op, bound in specs)


def _reaches(specs: tuple[tuple[str, Version], ...], version: Version) -> bool:
    """True when some allowed version is `version` or newer."""
    for op, bound in specs:
        if (op == "<" and bound <= version) or (op == "<=" and bound < version) or (op == "==" and bound < version):
            return False
    return True


def _floor(specs: tuple[tuple[str, Version], ...]) -> Optional[Version]:
    floors = [bound for op, bound in specs if op in (">=", "==")]
    return max(floors) if floors else None


# ---------------------------------------------------------------- verdict

METHOD = ("Read the requirement for the package in pyproject.toml (dependencies, optional dependencies, dependency groups) "
          "as a list of plain comparisons, and compared the version the README names with them; read the imports of the "
          "target's own code to know which packages it uses.")
_NOT_INSPECTED = (
    "requirements files, constraints files and lock files (uv.lock, poetry.lock, Pipfile.lock): one may pin a version a "
    "range allows",
    "packages the system or an install script provides",
    "environment markers: a requirement with one is never settled by this reading",
    "the version installed on any machine: nothing is installed or run",
)


def _done(claim: DependencyClaim, state: State, evidence: list[Source], reason: str) -> Verdict:
    basis: Basis = "direct" if state in (State.EVIDENCE_SUPPORTS, State.EVIDENCE_CONTRADICTS) else (
        "inferred" if evidence else "none")
    return Verdict(state, Provenance(claim=f'"{claim.words}" (read as: {claim.normal})', claim_at=Source("README", claim.line),
                                     evidence=tuple(evidence), method=METHOD, basis=basis,
                                     not_inspected=_NOT_INSPECTED, reason=reason))


def _shown(version: Version) -> str:
    return ".".join(str(p) for p in version)


def judge_dependency(claim: DependencyClaim, ev: DependencyEvidence) -> Verdict:
    """The verdict for one dependency claim whose package `ev.knows`."""
    required = ev.declared.get(claim.name, [])
    runtime = [r for r in required if not r.where]
    sources = [Source("pyproject.toml", r.line, f"declares {r.text}" + (f" in {r.where}" if r.where else "")) for r in required]
    if not runtime:
        if required:
            where = ", ".join(sorted({r.where for r in required}))
            return _done(claim, State.EVIDENCE_INSUFFICIENT, sources,
                         f"pyproject.toml declares {claim.package} only as an optional dependency ({where}), not a runtime "
                         "one; that does not settle the version the README names.")
        found = ev.imported[claim.name]
        return _done(claim, State.EVIDENCE_INSUFFICIENT, [found],
                     f"The code imports {claim.package}, and pyproject.toml declares no version of it; nothing here shows "
                     "the version the README names.")
    if len(runtime) > 1 or runtime[0].marker or runtime[0].opaque:
        why = ("an environment marker" if any(r.marker for r in runtime) else
               "more than one requirement" if len(runtime) > 1 else "a form this reader does not take (a URL, ~=, === or a wildcard)")
        return _done(claim, State.EVIDENCE_INSUFFICIENT, sources,
                     f"pyproject.toml declares {claim.package} with {why}; the version the README names is not settled.")
    declared = runtime[0]
    specs = declared.specs
    shown = declared.text.strip()
    if claim.kind == "exact":
        if not _allows(specs, claim.version):
            return _done(claim, State.EVIDENCE_CONTRADICTS, sources,
                         f"The README pins {claim.package} to {claim.written}, and pyproject.toml declares \"{shown}\", "
                         f"which does not allow {claim.written}. pip would refuse that version.")
        if ("==", claim.version) in specs:
            return _done(claim, State.EVIDENCE_SUPPORTS, sources,
                         f"pyproject.toml pins {claim.package} to {claim.written}. That shows what is declared, not what is installed.")
        return _done(claim, State.EVIDENCE_INSUFFICIENT, sources,
                     f"The README pins {claim.package} to {claim.written}; pyproject.toml declares \"{shown}\", which allows "
                     "it but is a range, not a pin. A lock file may pin it, and none is read.")
    if not _reaches(specs, claim.version):
        return _done(claim, State.EVIDENCE_CONTRADICTS, sources,
                     f"The README says {claim.package} {claim.written} or newer is required, and pyproject.toml declares "
                     f"\"{shown}\", which allows no version that new. pip would refuse it.")
    if _floor(specs) == claim.version:
        return _done(claim, State.EVIDENCE_SUPPORTS, sources,
                     f"pyproject.toml declares \"{shown}\", a floor of {claim.written}. That shows what is declared, "
                     "not what is installed.")
    return _done(claim, State.EVIDENCE_INSUFFICIENT, sources,
                 f"The README says {claim.package} {claim.written} or newer is required; pyproject.toml declares \"{shown}\", "
                 "whose floor is not that version. Nothing here shows the code needs the newer one, or does not.")
