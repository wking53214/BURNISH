"""Platform claims: identification, evidence and verdict for what a README says about the systems the program runs on.

A claim names Linux, macOS or Windows and says one of three things about them:

  * works: "runs on Linux, macOS and Windows", "Burnish works on macOS", "Windows is supported",
  * tested: "CI runs on Linux and Windows", "tested on macOS", "the tests run on Windows",
  * denied: "Windows is not supported", "does not run on Windows".

The claim must be about the whole program: the subject is empty ("Runs on Linux"), the project's name, a word such as
"the tool" or "the program", or the systems themselves ("Windows is supported"). Another subject ("Warden runs on Linux",
"the finish command does not run on Windows") or only a pronoun ("It runs on Windows") is not read: the sentence stays in
the census. "CI" or "the tests" as the subject make a tested claim.

The evidence and what each source may do:

  * the Operating System classifiers in pyproject.toml ("Microsoft :: Windows", "MacOS", "POSIX :: Linux", "OS
    Independent") and the runners of every CI job that runs the project (runs-on, read through matrix values, include and
    exclude, in .github/workflows) can only support. A system they do not list leaves the claim EVIDENCE_INSUFFICIENT. A
    tested claim is backed by CI only. A job that runs no install of the project, no pytest, tox or nox (a Rust build, a
    docs job) backs nothing; nor does a job with an `if:` of its own, a step that runs only on some systems, or a runner
    this reader does not know (self-hosted, a label list, a group).
  * a denial is never contradicted and never supported: no file shows a system is unsupported. It is NOT_CHECKED, changes
    no outcome, and is set against the README's other claims.
  * the README itself (the owner's choice A, Nov 28): a works claim and a denial that name the same system, both current
    and both about the whole program, contradict each other. Both are EVIDENCE_CONTRADICTS, each names the other's line,
    and neither verdict says which one is wrong.

Not claims, and never read: history, dated statements, wishes and rules, quotations, reported speech, questions,
conditions ("if you are on Windows, use WSL"), headings, table cells, blockquotes, scoped claims ("except finish"), a
record of what was not done ("not tested on Windows"), and a sentence that names another system (POSIX, Unix, FreeBSD,
WSL), for which there is no evidence to read.

WHAT IT DOES NOT OWN
    Running anything. A CI job set up on a system does not show it passed there, or which of its tests ran there (a job
    may leave tests out by name), and a classifier is what the author declares. Both are said in every verdict.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from ..provenance import Basis, Provenance, Source
from .identify import _HISTORY, _QUOTED, _REPORTED, _WHOLE, _WISH, _YEAR, _clauses
from .sentences import Piece
from .verdict import State, Verdict

__all__ = ["PlatformClaim", "PlatformEvidence", "platform_claims", "read_platforms", "judge_platform", "clashes", "judge_clash", "METHOD"]

#: The systems this reader takes, in the order a list names them.
SYSTEMS = ("linux", "macos", "windows")
_SHOWN = {"linux": "Linux", "macos": "macOS", "windows": "Windows"}


@dataclass(frozen=True)
class PlatformClaim:
    """One claim about the systems the whole program runs on, in normal form."""

    words: str  # the README's own words (the clause)
    line: int
    kind: str  # "works", "tested" or "denied"
    systems: tuple[str, ...]  # in SYSTEMS order

    @property
    def shown(self) -> str:
        names = [_SHOWN[s] for s in self.systems]
        return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]

    @property
    def normal(self) -> str:
        verb = {"works": "runs on", "tested": "is tested on", "denied": "does not run on"}[self.kind]
        return f"{verb} {self.shown}"


# ---------------------------------------------------------------- identification

#: A system's name, not a runner image's ("windows-2025", "macos-15" and "ubuntu-latest" name images, read only in CI).
_SYSTEM = re.compile(r"\b(?:(?P<linux>linux)|(?P<macos>macos|mac\s+os(?:\s+x)?|os\s+x)|(?P<windows>windows))(?![\w-])", re.I)
#: A system this reader has no evidence for: a clause naming one is not read.
_OTHER_SYSTEM = re.compile(r"\b(?:posix|unix|freebsd|openbsd|netbsd|bsd|wsl|solaris|android|ios|cygwin|windows\s+subsystem)\b", re.I)
_WORD = re.compile(r"[A-Za-z0-9_'’.+-]+")
#: Where one clause holds two claims: "runs on Linux and macOS, not on Windows", "..., so finish does not run on Windows".
_SPLIT = re.compile(r",\s+(?=not\b)|,\s+(?:so|and|but|while|whereas|yet)\s+|\s+but\s+", re.I)
#: "tests" and "test" are left out: "Tests run on Linux" has the subject "tests" and the verb "run".
_VERB = frozenset({"runs", "run", "works", "work", "supports", "support", "supported", "tested"})
_NEGATOR = frozenset(
    {
        "not",
        "never",
        "isn't",
        "aren't",
        "doesn't",
        "don't",
        "cannot",
        "can't",
        "unsupported",
        "isn’t",
        "aren’t",
        "doesn’t",
        "don’t",
        "can’t",
        "no",
    }
)
_TESTED_SUBJECT = frozenset({"ci", "tests", "test", "suite", "matrix", "jobs", "job"})
_TESTED_VERB = frozenset({"tested"})
_CONDITION = frozenset({"if", "unless", "whether", "suppose", "assuming", "when", "whenever"})
#: "for" scopes a claim to a part ("Windows is not supported for the finish command").
_SCOPED = frozenset({"except", "excluding", "besides", "apart", "other", "without", "for"})
#: Words that may stand in a subject about the whole program, beside the project's name and the systems.
_FILLER = _WHOLE | frozenset(
    {
        "and",
        "or",
        "is",
        "are",
        "also",
        "only",
        "fully",
        "officially",
        "both",
        "now",
        "this",
        "project",
        "not",
        "never",
        "isn't",
        "aren't",
        "doesn't",
        "don't",
        "cannot",
        "can't",
        "isn’t",
        "aren’t",
        "doesn’t",
        "don’t",
        "can’t",
        "does",
        "do",
        "on",
        "under",
        "well",
        "it's",
        "out",
        "box",
        "of",
        "same",
        "way",
        "equally",
    }
)
#: "required" and "needed" are past forms elsewhere; neither is a platform verb, but they stay out of history here too.
_PAST = _HISTORY - {"required", "needed"}


def platform_claims(piece: Piece, project: str) -> list[PlatformClaim]:
    """The platform claims `piece` makes about the whole program. Headings, table cells and blockquotes make none."""
    if piece.heading or piece.table or piece.blockquote or piece.text.rstrip().endswith("?"):
        return []
    out: list[PlatformClaim] = []
    for clause in _clauses(piece.text):
        text = _QUOTED.sub(" ", clause)
        if _OTHER_SYSTEM.search(text):
            continue
        whole = [w.lower().strip(".,") for w in _WORD.findall(text)]
        if (
            any(w in _PAST or w in _WISH or w in _REPORTED or w in _CONDITION or w in _SCOPED or _YEAR.match(w) for w in whole)
            or "other than" in text.lower()
        ):
            continue  # history, a dated statement, a wish or a rule, reported speech, a condition, a scoped claim
        previous: Optional[PlatformClaim] = None
        previous_read = False
        for part in _SPLIT.split(text):
            claim, read = _read_part(part.strip(), piece.line, project.lower(), previous, previous_read)
            if claim is not None:
                out.append(claim)
            previous, previous_read = claim, read
    return out


def _read_part(
    words: str, line: int, project: str, previous: Optional[PlatformClaim], previous_read: bool
) -> tuple[Optional[PlatformClaim], bool]:
    """One claim, and whether the part was read as being about the program (a following "not on Windows" inherits it)."""
    systems = tuple(s for s in SYSTEMS if any(m.group(s) for m in _SYSTEM.finditer(words)))
    plain = [w.lower().strip(".,") for w in _WORD.findall(_SYSTEM.sub(" ", words))]
    negated = any(w in _NEGATOR for w in plain)
    verbs = [i for i, w in enumerate(plain) if w in _VERB]
    if not verbs:
        if plain[:1] == ["not"] and previous_read and systems and previous is not None and previous.kind == "works":
            return PlatformClaim(words, line, "denied", systems), True  # "..., not on Windows" after a works claim
        return None, False
    subject = [w for w in plain[: verbs[0]] if w not in _FILLER and w != project]
    # "runs on Linux in CI" is about CI wherever the word stands
    tested = bool(set(plain[: verbs[0]]) & _TESTED_SUBJECT) or plain[verbs[0]] in _TESTED_VERB or "ci" in plain
    if tested:
        subject = [w for w in subject if w not in _TESTED_SUBJECT]
    if subject or not systems:
        return None, False  # another subject (a pronoun, a command, another project), or no system this reader takes
    if negated and tested:
        return None, False  # "not tested on Windows": a record of what was not done
    kind = "denied" if negated else "tested" if tested else "works"
    return PlatformClaim(words, line, kind, systems), True


# ---------------------------------------------------------------- evidence


@dataclass
class PlatformEvidence:
    """What the tree says about the systems the program runs on, each with where it says it."""

    classifiers: dict[str, Source] = field(default_factory=dict)
    ci: dict[str, Source] = field(default_factory=dict)
    ci_files: list[str] = field(default_factory=list)
    ci_unread: list[Source] = field(default_factory=list)  # runners not understood, jobs that cannot back a claim


_CLASSIFIERS = (
    ("Operating System :: OS Independent", SYSTEMS),
    ("Operating System :: Microsoft :: Windows", ("windows",)),
    ("Operating System :: MacOS", ("macos",)),
    ("Operating System :: POSIX :: Linux", ("linux",)),
)


def read_platforms(root: Path) -> PlatformEvidence:
    """The Operating System classifiers from pyproject.toml, and the runners of every CI job that runs the project."""
    ev = PlatformEvidence()
    _read_pyproject(root, ev)
    _read_ci(root, ev)
    return ev


def _read_pyproject(root: Path, ev: PlatformEvidence) -> None:
    try:
        text = (root / "pyproject.toml").read_text(encoding="utf-8")
        project = tomllib.loads(text).get("project", {})
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
        return
    lines = text.splitlines()
    items = project.get("classifiers") if isinstance(project, dict) else None
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, str):
            continue
        for prefix, systems in _CLASSIFIERS:
            if item == prefix or item.startswith(prefix + " ::"):
                at = next((n for n, line in enumerate(lines, 1) if item in line), 0)
                for system in systems:
                    ev.classifiers.setdefault(system, Source("pyproject.toml", at, f"classifier {item}"))


_KEY = re.compile(r"^(?P<indent>\s*)(?:-\s+)?(?P<key>[\w-]+)\s*:\s*(?P<value>.*?)\s*$")
_RUNS_PROJECT = re.compile(r"\bpytest\b|\btox\b|\bnox\b|\bpip\s+install\s+(?:-e\s+|--editable\s+)?[\"']?\.(?:[\[\"'\s]|$)")
_STEP_IF = re.compile(r"^\s*(?:-\s+)?if\s*:.*\b(?:runner\.os|matrix\.)", re.I)
_MATRIX_REF = re.compile(r"^\$\{\{\s*matrix\.([\w-]+)\s*\}\}$")


def _label_system(label: str) -> Optional[str]:
    low = label.lower()
    if low.startswith("ubuntu-"):
        return "linux"
    if low.startswith("windows-"):
        return "windows"
    if low.startswith("macos-"):
        return "macos"
    return None


def _unquote(value: str) -> str:
    value = value.strip()
    return value[1:-1] if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"" else value


@dataclass
class _Job:
    name: str
    indent: int
    lines: list[tuple[int, str]] = field(default_factory=list)  # (file line, text without comments)


def _jobs(lines: list[str]) -> list[_Job]:
    """The jobs of a workflow, each with its own lines (read by indentation, not by a YAML parser)."""
    out: list[_Job] = []
    in_jobs = False
    job_indent: Optional[int] = None
    for number, raw in enumerate(lines, 1):
        line = re.sub(r"\s+#.*$", "", raw).rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        if indent == 0:
            in_jobs = line.startswith("jobs:")
            job_indent = None
            continue
        if not in_jobs:
            continue
        if job_indent is None:
            job_indent = indent
        if indent == job_indent:
            key = _KEY.match(line)
            if key:
                out.append(_Job(key["key"], indent))
            continue
        if out:
            out[-1].lines.append((number, line))
    return out


def _matrix_values(job: _Job, key: str) -> tuple[list[tuple[int, str]], set[str]]:
    """The values `key` takes in the job's matrix (the list and include entries), and those an exclude entry names."""
    values: list[tuple[int, str]] = []
    excluded: set[str] = set()
    section = ""
    section_indent = -1
    for i, (number, line) in enumerate(job.lines):
        indent = len(line) - len(line.lstrip())
        match = _KEY.match(line)
        if match and match["key"] in ("include", "exclude") and not match["value"]:
            section, section_indent = match["key"], indent
            continue
        if section and indent <= section_indent:
            section = ""
        if not match or match["key"] != key:
            continue
        value = match["value"]
        if section == "exclude":
            excluded.add(_unquote(value))
        elif value.startswith("[") and value.endswith("]"):
            values += [(number, _unquote(v)) for v in value[1:-1].split(",") if v.strip()]
        elif value:
            values.append((number, _unquote(value)))
        else:  # a block list on the lines below
            for n, nested in job.lines[i + 1 :]:
                item = re.match(r"^(\s*)-\s+(.+)$", nested)
                if not item or len(item[1]) <= indent:
                    break
                values.append((n, _unquote(item[2])))
    return values, excluded


def _read_ci(root: Path, ev: PlatformEvidence) -> None:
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
        for job in _jobs(lines):
            _read_job(job, relative, ev)


def _read_job(job: _Job, relative: str, ev: PlatformEvidence) -> None:
    own = [(n, line) for n, line in job.lines if len(line) - len(line.lstrip()) == job.indent + 2]
    runs_on = next(((n, m["value"]) for n, line in own if (m := _KEY.match(line)) and m["key"] == "runs-on"), None)
    first = job.lines[0][0] if job.lines else 0
    if not any(_RUNS_PROJECT.search(line) for _, line in job.lines):
        return  # a job that does not run the project backs nothing, and is not worth naming
    if any((m := _KEY.match(line)) and m["key"] == "if" for _, line in own):
        ev.ci_unread.append(Source(relative, first, f"job {job.name} runs only under a condition"))
        return
    if any(_STEP_IF.match(line) for _, line in job.lines):
        ev.ci_unread.append(Source(relative, first, f"job {job.name} has steps that run only on some systems"))
        return
    if runs_on is None or not runs_on[1]:
        ev.ci_unread.append(Source(relative, runs_on[0] if runs_on else first, f"job {job.name} has no runs-on label this reader takes"))
        return
    number, value = runs_on
    reference = _MATRIX_REF.match(_unquote(value))
    if reference:
        labels, excluded = _matrix_values(job, reference[1])
        for n, label in labels:
            if label in excluded:
                ev.ci_unread.append(Source(relative, n, f"matrix value {label} is excluded"))
            else:
                _take(label, Source(relative, n), ev)
    else:
        _take(_unquote(value), Source(relative, number), ev)


def _take(label: str, at: Source, ev: PlatformEvidence) -> None:
    system = _label_system(label)
    if system is None or "${{" in label:
        ev.ci_unread.append(
            Source(
                at.path,
                at.line,
                f"runner {label} is not a GitHub-hosted image this reader knows (self-hosted, a label list or a group backs nothing)",
            )
        )
        return
    ev.ci.setdefault(system, Source(at.path, at.line, f"a CI job that runs the project runs on {label}"))


# ---------------------------------------------------------------- verdict

METHOD = (
    "Read the README clause for the systems it names (Linux, macOS, Windows), what it says of them (runs on, tested "
    "on, not supported) and whether its subject is the whole program; then read the Operating System classifiers in "
    "pyproject.toml and the runners of every job in .github/workflows that runs the project. The classifiers and CI "
    "can only support a claim; only the README's own other sentences can contradict one."
)
_NOT_INSPECTED = (
    "whether the program works on any system: nothing was run",
    "whether a CI job passed, and which tests it ran or left out",
    "CI outside .github/workflows, self-hosted runners, and reusable workflows",
)


def _done(claim: PlatformClaim, state: State, evidence: list[Source], reason: str) -> Verdict:
    basis: Basis = "inferred" if evidence else "none"
    return Verdict(
        state,
        Provenance(
            claim=f'"{claim.words}" (read as: {claim.normal})',
            claim_at=Source("README", claim.line),
            evidence=tuple(evidence),
            method=METHOD,
            basis=basis,
            not_inspected=_NOT_INSPECTED,
            reason=reason,
        ),
    )


def judge_platform(claim: PlatformClaim, ev: PlatformEvidence) -> Verdict:
    """The verdict for one platform claim, the README's other claims set aside (see `clashes`)."""
    if claim.kind == "denied":
        return _done(
            claim,
            State.NOT_CHECKED,
            [],
            f"The README says it does not run on {claim.shown}. No file can show a "
            "system is unsupported (CI and the classifiers only list where it runs), so a denial is never called "
            "false; it is set against the README's other platform claims.",
        )
    backed = dict(ev.ci) if claim.kind == "tested" else {**ev.classifiers, **ev.ci}
    evidence = [backed[s] for s in claim.systems if s in backed] + ev.ci_unread[:3]
    missing = [s for s in claim.systems if s not in backed]
    if not missing:
        where = "CI runs the project on" if claim.kind == "tested" else "The classifiers or CI list"
        return _done(
            claim,
            State.EVIDENCE_SUPPORTS,
            evidence,
            f"{where} {claim.shown}. That shows what is declared, not that a job passed or the program works there.",
        )
    sources = "the CI jobs that run the project" if claim.kind == "tested" else "the classifiers or the CI jobs that run the project"
    found = "" if ev.ci_files else " (there is no workflow in .github/workflows)"
    unread = f" ({'; '.join(u.what for u in ev.ci_unread[:3])})" if ev.ci_unread else ""
    names = ", ".join(_SHOWN[s] for s in missing)
    return _done(
        claim,
        State.EVIDENCE_INSUFFICIENT,
        evidence,
        f"{names} is not listed by {sources}{found}{unread}; a system missing from them is not evidence the claim is false.",
    )


def clashes(claims: list[PlatformClaim]) -> dict[int, list[PlatformClaim]]:
    """For each claim (by its index), the claims of the README that say the opposite about one of its systems.

    Only a works claim and a denial clash (the owner's choice A, Nov 28). A tested claim is about CI, not the program.
    """
    out: dict[int, list[PlatformClaim]] = {}
    for i, a in enumerate(claims):
        for b in claims:
            if {a.kind, b.kind} == {"works", "denied"} and set(a.systems) & set(b.systems):
                out.setdefault(i, []).append(b)
    return out


def judge_clash(claim: PlatformClaim, others: list[PlatformClaim], readme: str, at: Callable[[int, str], Source]) -> Verdict:
    """EVIDENCE_CONTRADICTS for a claim the README itself contradicts. `at` gives the README file's Source for a text line."""
    system = next(s for s in claim.systems if any(s in o.systems for o in others))
    works, denied = (claim, others[0]) if claim.kind == "works" else (others[0], claim)
    here, there = at(works.line, "").line, at(denied.line, "").line
    evidence = [at(o.line, f'the README says "{o.words}"') for o in others]
    return _done(
        claim,
        State.EVIDENCE_CONTRADICTS,
        evidence,
        f"{readme} says it runs on {_SHOWN[system]} (line {here}) and that it does not (line {there}). Both are "
        "read as present claims about the whole program, so one of them is false; Burnish cannot tell which.",
    )
