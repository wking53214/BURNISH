"""Python version claims: identification, evidence and verdict for what a README says about the Python versions it runs on.

A claim names Python versions and says one of three things about them:

  * works: "works on Python 3.9 or newer", "Python 3.11+", "requires Python >= 3.11", "supports Python 3.11 to 3.13",
    "Python 3.11 or newer" written alone after a sentence,
  * tested: "tested on Python 3.13", "CI runs 3.11, 3.12 and 3.13" (a sentence that names Python before the list),
  * denied: "Python 2 is not supported", "Python 3.10 is end-of-life".

The versions are a minimum ("or newer", "+", ">=", "at least", "requires Python 3.11"), a range ("3.11 to 3.13",
"3.11-3.13") or a list. A minimum states the lowest version and every one after it (the owner's choice A, Nov 27).

The evidence and what each source may do:

  * requires-python in pyproject.toml is what pip enforces. It is the only source that may contradict a claim: a works
    claim is contradicted when pip refuses a version it names, a cap below a minimum's open end included. It supports a
    works claim when it allows exactly the versions named, and a denial when it refuses every version denied.
  * the classifiers and the CI matrix (.github/workflows) can only support: a named version they list is backed, a named
    version they do not list leaves the claim EVIDENCE_INSUFFICIENT. A minimum is open, so no list can cover it.
  * a denial is never contradicted (pip allowing a version does not show the author supports it), and a tested claim is
    never contradicted (only CI speaks to testing, and its silence is not falsity).

Not claims, and never read: history, dated statements, wishes and rules, quotations, reported speech, questions,
conditions ("if you are on Python 3.9, use 0.4"), headings, table cells, blockquotes, a major version alone in a positive
claim ("works on Python 3"), a record of what was not done ("not tested on 3.14"), a sentence about Python itself rather
than the program ("use pyenv to install Python 3.9"), and a list with no claim verb ("Not run: CI on GitHub, Python 3.11
and 3.12, the Rust jobs"). Patch levels are not compared: "3.11.4 or newer" is read as "3.11 or newer".

WHAT IT DOES NOT OWN
    Running anything. pip enforcing a version range does not show the program works on each version, and a CI matrix
    listing a version does not show its job passed. Both are said in every verdict this module gives.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from ..provenance import Basis, Provenance, Source
from .identify import _HISTORY, _QUOTED, _REPORTED, _WISH, _YEAR, _clauses
from .sentences import Piece
from .verdict import State, Verdict

__all__ = ["VersionClaim", "VersionEvidence", "version_claims", "read_versions", "judge_version", "METHOD"]

Minor = tuple[int, int]
#: Every version a claim can name: 2.0 to 2.7 and 3.0 to 3.40. A minimum "3.11 or newer" is 3.11 to 3.40.
_UNIVERSE: tuple[Minor, ...] = tuple((2, m) for m in range(8)) + tuple((3, m) for m in range(41))


@dataclass(frozen=True)
class VersionClaim:
    """One claim about Python versions, in normal form."""

    words: str                     # the README's own words (the clause)
    line: int
    kind: str                      # "works", "tested" or "denied"
    versions: frozenset[Minor]     # every version the claim names
    shown: str                     # the versions as the claim names them: "3.11 or newer", "3.11 to 3.13", "2"
    open_ended: bool = False       # a minimum: "or newer", "+", ">="

    @property
    def normal(self) -> str:
        verb = {"works": "works on", "tested": "is tested on", "denied": "does not support"}[self.kind]
        return f"{verb} Python {self.shown}"


# ---------------------------------------------------------------- identification

_TOKEN = re.compile(r"""
    (?P<ver>(?<![\w.])[23]\.\d{1,2}(?:\.\d+)?\+?(?![\w]|\.\d))
  | (?P<num>(?<![\w.])\d+(?:\.\d+)*\+?(?![\w]))
  | (?P<word>[A-Za-z][A-Za-z'’+]*)
  | (?P<op>>=|<=|==|~=|>|<)
  | (?P<dash>[–-])
""", re.X)
_PYTHON = frozenset({"python", "cpython"})
_SHORT = re.compile(r"\b(?:c?python|py)(3)\.?(\d{1,2})\b", re.I)   # python3.12, py3.11, py311 -> Python 3.12
#: Words that may stand right before a version in a list of Python versions. Any other word ("CNS 3.2") ends the list.
_CONNECT = _PYTHON | frozenset({"and", "or", "to", "through", "thru", "between", "on", "with", "under", "against", "of",
                                "from", "runs", "run", "tests", "tested", "test", "supports", "supported", "support",
                                "requires", "require", "required", "needs", "need", "version", "versions", "ci", "least",
                                "minimum", "min", "is", "are", "also", "matrix", "targets", "target", "for", "works",
                                "work", "uses", "use", "covers", "both", "either"})
_NEWER = frozenset({"newer", "later", "higher", "above", "up", "greater"})
_OLDER = frozenset({"older", "earlier", "lower", "below"})
_RANGE = frozenset({"to", "through", "thru"})
_AT_LEAST = frozenset({"least", "minimum", "min"})
_NEED = frozenset({"requires", "require", "required", "needs", "need"})
_NEGATOR = frozenset({"not", "never", "isn't", "aren't", "doesn't", "don't", "cannot", "can't", "unsupported",
                      "isn’t", "aren’t", "doesn’t", "don’t", "can’t"})
#: A status that withdraws support ("end-of-life" too): read as a denial, which is never contradicted.
_WITHDRAWN = frozenset({"deprecated", "eol", "unmaintained", "dropped", "removed"})
#: A condition: "if you are on Python 3.9, use 0.4" says nothing about this version of the program.
_CONDITION = frozenset({"if", "unless", "whether", "suppose", "assuming"})
_TESTED = frozenset({"tested", "test", "tests", "testing", "ci", "matrix"})
#: The verbs of a claim about the program and Python. "Use pyenv to install Python 3.9" is about Python, not the program.
_VERB = frozenset({"works", "work", "runs", "run", "supports", "support", "supported", "requires", "require",
                   "required", "needs", "need", "tested", "tests", "test", "targets", "target", "compatible"})
#: "required" and "needed" are past forms in the requirement reader, but "Python 3.11 is required" is present tense.
_PAST = _HISTORY - {"required", "needed"}
#: A clause with no verb is read only when it is little more than the versions: "Python 3.11 or newer".
_FRAGMENT_WORDS = _PYTHON | _NEWER | _AT_LEAST | _RANGE | {"or", "and", "at", "version", "versions", "between"}
_MOST_OTHER_WORDS = 0


@dataclass
class _Mention:
    major: int
    minor: Optional[int]
    plus: bool
    at: int                   # token index


def version_claims(piece: Piece) -> list[VersionClaim]:
    """The Python version claims `piece` makes. Headings, table cells and blockquotes make none."""
    if piece.heading or piece.table or piece.blockquote:
        return []
    out = []
    seen_python = False
    for clause in _clauses(piece.text):
        text = _SHORT.sub(r"Python \1.\2", _QUOTED.sub(" ", clause))
        tokens = [(m.lastgroup or "", m.group(0)) for m in _TOKEN.finditer(text)]
        claim, seen_python = _read_clause(clause.strip(), tokens, piece.line, seen_python)
        if claim is not None:
            out.append(claim)
    return out


def _read_clause(words: str, tokens: list[tuple[str, str]], line: int,
                 seen_python: bool) -> tuple[Optional[VersionClaim], bool]:
    plain = [t.lower().rstrip(".") for kind, t in tokens if kind == "word"]
    mentions = _mentions(tokens, seen_python)
    seen_python = seen_python or any(w in _PYTHON for w in plain)
    if not mentions or words.rstrip().endswith("?"):
        return None, seen_python   # nothing named, or a question
    if any(w in _PAST or w in _WISH or w in _REPORTED for w in plain) or any(
            kind == "num" and _YEAR.match(t) for kind, t in tokens) or any(w in _CONDITION for w in plain):
        return None, seen_python   # history, a dated statement, a wish or a rule, reported speech, a condition
    negated = any(w in _NEGATOR or w in _WITHDRAWN for w in plain) or "end-of-life" in words.lower()
    tested = any(w in _TESTED for w in plain)
    if negated and tested:
        return None, seen_python   # "not tested on 3.14": a record of what was not done
    if not any(w in _VERB for w in plain) and sum(w not in _FRAGMENT_WORDS for w in plain) > _MOST_OTHER_WORDS:
        return None, seen_python   # a list of things, not a claim about them
    if any(w in _OLDER for w in plain) or any(kind == "op" and t in ("<", "<=", "==", "~=") for kind, t in tokens):
        return None, seen_python   # an upper bound or an exact pin: a shape this reader does not take
    kind = "denied" if negated else "tested" if tested else "works"
    shaped = _shape(mentions, tokens, plain, kind)
    if shaped is None:
        return None, seen_python
    versions, shown, open_ended = shaped
    return VersionClaim(words, line, kind, versions, shown, open_ended), seen_python


def _mentions(tokens: list[tuple[str, str]], seen_python: bool) -> list[_Mention]:
    """The versions a clause names after the word Python (in it or in an earlier clause of the sentence)."""
    out: list[_Mention] = []
    python = seen_python
    previous = ""
    for i, (kind, text) in enumerate(tokens):
        low = text.lower()
        if kind == "word" and low in _PYTHON:
            python = True
        elif python and kind == "ver" and (previous in _CONNECT or previous in ("ver", "op", "dash", "num")):
            release, plus = text.rstrip("+"), text.endswith("+")
            major, minor = release.split(".")[:2]
            out.append(_Mention(int(major), int(minor), plus, i))
        elif python and kind == "num" and text.rstrip("+") in ("2", "3") and previous in _PYTHON:
            out.append(_Mention(int(text.rstrip("+")), None, text.endswith("+"), i))
        previous = low if kind == "word" else kind
    return out


def _shape(mentions: list[_Mention], tokens: list[tuple[str, str]], plain: list[str],
           kind: str) -> Optional[tuple[frozenset[Minor], str, bool]]:
    """The versions named, how to show them, and whether they are an open minimum. None when nothing pip can judge."""
    named = [m for m in mentions if m.minor is not None]
    if kind != "denied" or named:
        mentions = named            # "works on Python 3" names no version pip can refuse
    if not mentions:
        return None
    first = mentions[0]
    between = [t.lower() for k, t in tokens[first.at + 1:mentions[1].at]] if len(mentions) > 1 else []
    before = [t for k, t in tokens[:first.at]]
    floor = (first.plus or any(t in (">=", ">") for t in before[-2:])
             or any(a in ("or", "and") and b in _NEWER
             for a, b in zip(plain, plain[1:], strict=False))
             or any(w in _AT_LEAST for w in plain)
             or (len(mentions) == 1 and any(w in _NEED for w in plain)))
    if first.minor is None:         # a denied major: every version of it
        return frozenset(v for v in _UNIVERSE if v[0] == first.major), str(first.major), False
    low = (first.major, first.minor)
    if floor:
        exclusive = ">" in before[-2:] and ">=" not in before[-2:]
        versions = frozenset(v for v in _UNIVERSE if v > low or (v == low and not exclusive))
        shown = f"above {first.major}.{first.minor}" if exclusive else f"{first.major}.{first.minor} or newer"
        return versions, shown, True
    if len(mentions) == 2 and (any(w in _RANGE for w in between) or "dash" in [k for k, _ in tokens[first.at:mentions[1].at]]
                               or "between" in plain):
        second = mentions[1]
        assert second.minor is not None
        high = (second.major, second.minor)
        versions = frozenset(v for v in _UNIVERSE if low <= v <= high)
        return versions, f"{low[0]}.{low[1]} to {high[0]}.{high[1]}", False
    points: list[Minor] = sorted({(m.major, m.minor) for m in mentions if m.minor is not None})
    labels = [f"{a}.{b}" for a, b in points]
    return frozenset(points), (", ".join(labels[:-1]) + " and " + labels[-1]) if len(labels) > 1 else labels[0], False


# ---------------------------------------------------------------- evidence

_CLAUSE = re.compile(r"^\s*(~=|==|!=|<=|>=|<|>)\s*(\d+(?:\.\d+)*)(\.\*)?\s*$")
_PATCHES = range(61)


@dataclass(frozen=True)
class _Spec:
    text: str
    clauses: tuple[tuple[str, tuple[int, ...], bool], ...]

    def allows(self, version: tuple[int, int, int]) -> bool:
        return all(_holds(op, release, wild, version) for op, release, wild in self.clauses)

    def state(self, minor: Minor) -> str:
        """"all", "some" or "none": how many releases of `minor` (3.11.0 to 3.11.60) pip would install on."""
        hits = sum(self.allows((minor[0], minor[1], p)) for p in _PATCHES)
        return "all" if hits == len(_PATCHES) else "none" if hits == 0 else "some"


def _pad(release: tuple[int, ...]) -> tuple[int, ...]:
    return (release + (0, 0, 0))[:max(3, len(release))]


def _holds(op: str, release: tuple[int, ...], wild: bool, version: tuple[int, int, int]) -> bool:
    v, r = _pad(version), _pad(release)
    if op in ("==", "!=") and wild:
        same = v[:len(release)] == release
        return same if op == "==" else not same
    if op == "==":
        return v == r
    if op == "!=":
        return v != r
    if op == "~=":
        return v >= r and v[:len(release) - 1] == release[:-1]
    return {">=": v >= r, "<=": v <= r, ">": v > r, "<": v < r}[op]


def _parse_spec(text: str) -> Optional[_Spec]:
    """requires-python as clauses, or None when any part is not a plain version comparison."""
    parts = [p for p in text.split(",")]
    clauses = []
    for part in parts:
        match = _CLAUSE.match(part)
        if not match or (match[3] and match[1] not in ("==", "!=")) or (match[1] == "~=" and "." not in match[2]):
            return None
        clauses.append((match[1], tuple(int(x) for x in match[2].split(".")), bool(match[3])))
    return _Spec(text, tuple(clauses)) if clauses else None


@dataclass
class VersionEvidence:
    """What the tree says about Python versions, each with where it says it."""

    spec: Optional[_Spec] = None
    spec_at: Optional[Source] = None
    spec_problem: str = ""                                          # why requires-python could not be used
    classifiers: dict[Minor, Source] = field(default_factory=dict)
    ci: dict[Minor, Source] = field(default_factory=dict)
    ci_files: list[str] = field(default_factory=list)
    ci_unread: list[Source] = field(default_factory=list)          # matrix values not understood or not a version


_CLASSIFIER = re.compile(r"^Programming Language :: Python :: (\d)\.(\d+)$")


def read_versions(root: Path) -> VersionEvidence:
    """requires-python and the classifiers from pyproject.toml, and the Python versions every CI matrix lists."""
    ev = VersionEvidence()
    _read_pyproject(root, ev)
    _read_ci(root, ev)
    return ev


def _line_of(lines: list[str], pattern: re.Pattern[str]) -> int:
    return next((n for n, line in enumerate(lines, 1) if pattern.search(line)), 0)


def _read_pyproject(root: Path, ev: VersionEvidence) -> None:
    path = root / "pyproject.toml"
    try:
        text = path.read_text(encoding="utf-8")
        project = tomllib.loads(text).get("project", {})
    except FileNotFoundError:
        ev.spec_problem = "there is no pyproject.toml"
        return
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
        ev.spec_problem = "pyproject.toml could not be parsed"
        return
    lines = text.splitlines()
    requires = project.get("requires-python") if isinstance(project, dict) else None
    if not isinstance(requires, str):
        ev.spec_problem = "pyproject.toml has no requires-python"
    else:
        ev.spec = _parse_spec(requires)
        ev.spec_at = Source("pyproject.toml", _line_of(lines, re.compile(r"^\s*requires-python\s*=")),
                            f'requires-python = "{requires}"')
        if ev.spec is None:
            ev.spec_problem = f'requires-python "{requires}" is not a list of plain version comparisons this reader takes'
    for item in (project.get("classifiers") or []) if isinstance(project, dict) else []:
        match = _CLASSIFIER.match(str(item)) if isinstance(item, str) else None
        if match:
            minor = (int(match[1]), int(match[2]))
            at = _line_of(lines, re.compile(re.escape(item)))
            ev.classifiers[minor] = Source("pyproject.toml", at, f"classifier {item}")


_KEY = re.compile(r"^(?P<indent>\s*)(?:-\s+)?(?P<key>python-version|python_version|python)\s*:\s*(?P<value>.*?)\s*$")
_ITEM = re.compile(r"^\s*-\s*(?P<value>.+?)\s*$")
_EXCLUDE = re.compile(r"^(?P<indent>\s*)exclude\s*:\s*$")
_NUMBER = re.compile(r"^(\d)\.(\d+)$")


def _read_ci(root: Path, ev: VersionEvidence) -> None:
    folder = root / ".github" / "workflows"
    try:
        files = sorted(p for p in folder.iterdir() if p.suffix in (".yml", ".yaml") and p.is_file())
    except OSError:
        return
    for path in files:
        relative = path.relative_to(root).as_posix()
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            ev.ci_unread.append(Source(relative, 0, "could not be read"))
            continue
        ev.ci_files.append(relative)
        excluded_at: Optional[int] = None
        for number, raw in enumerate(lines, 1):
            line = re.sub(r"\s+#.*$", "", raw)
            if not line.strip():
                continue
            indent = len(line) - len(line.lstrip())
            if excluded_at is not None and indent <= excluded_at:
                excluded_at = None
            exclude = _EXCLUDE.match(line)
            if exclude:
                excluded_at = len(exclude["indent"])
                continue
            key = _KEY.match(line)
            if key is None or excluded_at is not None:
                continue
            value = key["value"]
            if value.startswith("[") and value.endswith("]"):
                items = [(number, v) for v in value[1:-1].split(",") if v.strip()]
            elif value:
                items = [(number, value)]
            else:   # a block list on the lines below, deeper than the key
                items = []
                for n in range(number + 1, len(lines) + 1):
                    nested = _ITEM.match(lines[n - 1])
                    if not nested or len(lines[n - 1]) - len(lines[n - 1].lstrip()) <= len(key["indent"]):
                        break
                    items.append((n, nested["value"]))
            for n, item in items:
                _take(item.strip(), Source(relative, n), ev)


def _take(item: str, at: Source, ev: VersionEvidence) -> None:
    """One matrix value: a quoted version, an unquoted number (which YAML reads as a number), or something else."""
    if "${{" in item:
        return   # a reference to another key, read where that key is
    quoted = len(item) >= 2 and item[0] == item[-1] and item[0] in "'\""
    value = item[1:-1] if quoted else item
    match = _NUMBER.match(value)
    if match is None:
        ev.ci_unread.append(Source(at.path, at.line, f"{item} is not a plain Python version"))
        return
    if not quoted:   # YAML reads 3.10 as the number 3.1
        minor = (int(match[1]), int(str(float(value)).split(".")[1]))
        if f"{minor[0]}.{minor[1]}" != value:
            ev.ci_unread.append(Source(at.path, at.line, f"unquoted {value} is the number {minor[0]}.{minor[1]} to YAML"))
    else:
        minor = (int(match[1]), int(match[2]))
    ev.ci.setdefault(minor, Source(at.path, at.line, f"CI matrix lists Python {minor[0]}.{minor[1]}"))


# ---------------------------------------------------------------- verdict

METHOD = ("Read the README clause for the Python versions it names and what it says of them (works on, tested on, not "
          "supported); then read requires-python and the Programming Language :: Python classifiers in pyproject.toml, "
          "and the python-version values of every matrix in .github/workflows. Only requires-python, which pip enforces, "
          "may contradict a claim; the classifiers and CI can only support one.")
_NOT_INSPECTED = ("whether the program works on any version: nothing was run, and pip enforcing a range does not show it "
                  "works on each",
                  "whether a CI job passed, its conditions, and any CI outside .github/workflows",
                  "setup.cfg, setup.py, tox.ini and noxfile.py")


def _list(versions: list[Minor], most: int = 4) -> str:
    shown = [f"{a}.{b}" for a, b in versions[:most]]
    more = len(versions) - most
    return ", ".join(shown) + (f" and {more} more" if more > 0 else "")


def judge_version(claim: VersionClaim, ev: VersionEvidence) -> Verdict:
    """The verdict for one Python version claim."""
    named = sorted(claim.versions)
    evidence: list[Source] = [ev.spec_at] if ev.spec_at is not None else []
    if claim.kind != "tested":
        evidence += [ev.classifiers[v] for v in named if v in ev.classifiers][:4]
    evidence += [ev.ci[v] for v in named if v in ev.ci][:4]
    evidence += ev.ci_unread[:2]
    basis: Basis = "inferred" if evidence else "none"

    def done(state: State, reason: str) -> Verdict:
        return Verdict(state, Provenance(
            claim=f'"{claim.words}" (read as: {claim.normal})', claim_at=Source("README", claim.line),
            evidence=tuple(evidence), method=METHOD, basis=basis, not_inspected=_NOT_INSPECTED, reason=reason))

    spec = ev.spec
    states = {v: spec.state(v) for v in _UNIVERSE} if spec is not None else {}
    no_spec = ev.spec_problem or "requires-python could not be used"

    if claim.kind == "denied":
        if spec is not None and all(states[v] == "none" for v in named):
            return done(State.EVIDENCE_SUPPORTS, f'requires-python is "{spec.text}", so pip refuses to install on Python '
                        f"{claim.shown}, as the README says.")
        why = (f'requires-python is "{spec.text}", which allows some of Python {claim.shown}; pip allowing a version does '
               "not show the author supports it, so the denial is not settled") if spec is not None else no_spec
        return done(State.EVIDENCE_INSUFFICIENT, f"{why[0].upper()}{why[1:]}.")

    if claim.kind == "works" and spec is not None:
        refused = [v for v in named if states[v] == "none"]
        if refused:
            tail = (" The README's minimum is open, so it names every later version." if claim.open_ended
                    and refused[0] > named[0] else "")
            return done(State.EVIDENCE_CONTRADICTS, f'requires-python is "{spec.text}", so pip refuses to install on '
                        f"Python {_list(refused)}; the README says it works on Python {claim.shown}.{tail}")
        allowed = {v for v, s in states.items() if s == "all"}
        if allowed == set(named) and not any(s == "some" for s in states.values()):
            return done(State.EVIDENCE_SUPPORTS, f'requires-python is "{spec.text}", the same versions the README names '
                        f"(Python {claim.shown}). pip enforces this; it does not show the program works on each.")

    if claim.open_ended:
        if claim.kind == "works" and spec is not None:
            lowest = min((v for v, s in states.items() if s != "none"), default=None)
            reason = (f'requires-python is "{spec.text}"; the README names Python {claim.shown}, which is not the range pip '
                      "enforces, and nothing else can back an open range")
            if lowest is not None and lowest < named[0]:
                reason = (f'requires-python is "{spec.text}", which allows Python {lowest[0]}.{lowest[1]}; the README asks '
                          f"for {claim.shown}, which is stricter than pip, not false")
            return done(State.EVIDENCE_INSUFFICIENT, reason + ".")
        why = (no_spec if claim.kind == "works" else
               f"the README says it is tested on Python {claim.shown}, an open range no CI list can cover")
        return done(State.EVIDENCE_INSUFFICIENT, f"{why[0].upper()}{why[1:]}.")

    backed = set(ev.ci) if claim.kind == "tested" else set(ev.ci) | set(ev.classifiers)
    missing = [v for v in named if v not in backed]
    if not missing:
        where = "the CI matrix lists" if claim.kind == "tested" else "the classifiers or the CI matrix list"
        return done(State.EVIDENCE_SUPPORTS, f"{where[0].upper()}{where[1:]} Python {claim.shown}. That shows what is "
                    "declared, not that a job passed or the program works.")
    sources = "the CI matrix" if claim.kind == "tested" else "the classifiers or the CI matrix"
    found = "" if ev.ci_files or claim.kind != "tested" else " (there is no workflow in .github/workflows)"
    unread = f" ({ev.ci_unread[0].what})" if ev.ci_unread else ""
    return done(State.EVIDENCE_INSUFFICIENT, f"Python {_list(missing)} is not listed by {sources}{found}{unread}; a version "
                "missing from them is not evidence the claim is false.")

