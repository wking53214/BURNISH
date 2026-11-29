"""The poetry critic.

Its job is not to praise the code. It is allowed — required — to say:

    This isn't good enough yet.

It does not produce a beauty score. It reads the README and module prose
against what the tree declares, and it speaks about what was measured by
others: the suite result Warden ran and the findings Ghost Tools still
reports, both handed to it as `Facts`. It counts and detects nothing itself.

A README is allowed to contain negative findings. That is a feature.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from enum import Enum
from pathlib import Path
from typing import Optional

from cns.epistemic import EpistemicState
from cns.seat import Facts

from .verify.claims import ABSOLUTES, absolutes_at, judge, test_claims, unchecked_mentions
from .verify.drift import Drift, check_test_claims, check_tree_claims, claims_held_by_extras
from .files import find_readme, pyproject_problem_at
from .marked import line_number, source_line_map
from .measured import Measured, describe_suite, measure
from .narrative import Narrative, inspect_tree
from .provenance import Provenance, Source
from .textsafe import clean
from .verify.census import Mention, claim_like
from .verify.dependencies import dependency_claims, judge_dependency, read_dependencies
from .verify.evidence import read_tree
from .verify.identify import _QUOTED as _QUOTED_WORDS
from .verify.identify import requirement_claims
from .verify.judge import judge_requirement
from .verify.platform import clashes, judge_clash, judge_platform, platform_claims, read_platforms
from .verify.pyversion import judge_version, read_versions, version_claims
from .verify.sentences import pieces
from .verify.verdict import State, Verdict, verdict_of_row

#: Kinds of row that are findings about the tree rather than claims a document makes. They are reported with their
#: provenance like every other row, and the generated README section and the finisher's notes leave them out, as before.
TREE_FINDINGS = frozenset({"metadata", "parse", "suite", "history"})


@dataclass(frozen=True)
class Claim:
    """One claim a document makes, what kind of evidence backs it, and whether the tree agrees."""

    text: str
    location: str
    epistemic: EpistemicState
    supported: bool
    note: str
    #: "agrees", "disagrees" or "unmeasured" for a README number; empty for any other kind of claim.
    agreement: str = ""
    #: A description to print in place of `text` when `text` would repeat the README's own claim.
    label: str = ""
    #: What was checked: "tests", "pin", "dependencies", "absolute" or "cns" for a claim a document makes, or one of
    #: `TREE_FINDINGS` for a finding about the tree. Empty for a row made outside the critic.
    kind: str = ""
    #: Where the verdict comes from, so a reviewer can repeat it (see `burnish.provenance`). Every row the critic makes has one.
    provenance: Optional[Provenance] = None
    #: The verdict state the row ends in, with its trail (see `burnish.verify.verdict`). Every row with provenance has one.
    verdict: Optional[Verdict] = None


class Outcome(str, Enum):
    """The critic's top-level answer.

    FAIL: the evidence contradicts a claim, or the tree breaks a rule (a file that does not parse, a suite that is not
    green). INCOMPLETE: nothing is contradicted, but evidence a claim needs could not be had in this run (an unmeasured
    test count, a broken pyproject.toml, an import whose use was not checked). PASS: neither.
    """

    PASS = "PASS"
    FAIL = "FAIL"
    INCOMPLETE = "INCOMPLETE"


@dataclass(frozen=True)
class CriticReport:
    """The critic's whole answer: a verdict, the claims checked, and what is beautiful, ugly and unfinished."""

    target: str
    good_enough: bool
    verdict: str
    claims: tuple[Claim, ...]
    what_is_beautiful: tuple[str, ...]
    what_is_ugly: tuple[str, ...]
    what_is_unfinished: tuple[str, ...]
    unsupported: tuple[str, ...]
    unknown: tuple[str, ...]
    #: How many test-count claims the README prose makes (0 means none were found, which is not the same as "all fine").
    readme_test_claims: int = 0
    #: How many test counts the README mentions that are about something else (a file, a table row, a named subject).
    readme_unchecked: int = 0
    #: PASS, FAIL or INCOMPLETE. `good_enough` is True only for PASS.
    outcome: Outcome = Outcome.PASS
    #: Claims identified that no check exists for (NOT_CHECKED). They are listed and change no outcome.
    not_checked: tuple[Claim, ...] = ()
    #: Claim-like README sentences no check read (see `burnish.verify.census`), with README file lines. They change no
    #: outcome: they are listed so that silence is visible.
    unread: tuple[Mention, ...] = ()
    #: The README file name the census lines point into.
    readme_name: str = "README"

    def as_markdown(self) -> str:
        """The report as a markdown document."""
        lines = [
            f"# Claims critic: {self.target}",
            "",
            f"Outcome: {self.outcome.value}",
            "",
            self.verdict,
            "",
            "## Claims vs reality",
        ]
        for c in self.claims:
            mark = "supported" if c.supported else "UNSUPPORTED"
            if c.provenance is None:
                lines.append(f"- ({c.epistemic.value}, {mark}) {c.text} — {c.note}")
            else:   # the note is the provenance's reason, printed once with the rest of it
                lines.append(f"- ({c.epistemic.value}, {mark}) {c.text}")
                lines += c.provenance.lines()
                if c.verdict is not None:
                    lines.append(f"  - Verdict: {c.verdict.render()}")
        lines += ["", "## What is beautiful"]
        lines += [f"- {x}" for x in self.what_is_beautiful] or ["- (nothing recorded)"]
        lines += ["", "## What is still ugly"]
        lines += [f"- {x}" for x in self.what_is_ugly] or ["- (nothing recorded)"]
        lines += ["", "## What is unfinished"]
        lines += [f"- {x}" for x in self.what_is_unfinished] or ["- (nothing recorded)"]
        if self.unsupported:
            lines += ["", "## Unsupported"]
            lines += [f"- {x}" for x in self.unsupported]
        if self.not_checked:
            lines += ["", "## Identified, not checked", "", "These claims change no outcome: no check exists for their shape."]
            for c in self.not_checked:
                lines.append(f"- {c.text}")
                lines += c.provenance.lines() if c.provenance is not None else []
                if c.verdict is not None:
                    lines.append(f"  - Verdict: {c.verdict.render()}")
        if self.unread:
            lines += ["", "## Claim-like, not read", "",
                      "Found by word lists, not understood. No check read these, so each is neither supported nor "
                      "contradicted, and none changes the outcome."]
            lines += [f'- {", ".join(m.kinds)}: "{m.words}" ({self.readme_name} line {m.line})' for m in self.unread]
        if self.unknown:
            lines += ["", "## UNKNOWN"]
            lines += [f"- {x}" for x in self.unknown]
        return "\n".join(lines) + "\n"


@dataclass
class _Notes:
    """What the critic has noticed so far, in the order it noticed it."""

    claims: list[Claim] = field(default_factory=list)
    ugly: list[str] = field(default_factory=list)
    beautiful: list[str] = field(default_factory=list)
    unfinished: list[str] = field(default_factory=list)
    unsupported: list[str] = field(default_factory=list)
    unknown: list[str] = field(default_factory=list)
    #: The unsupported items that are contradictions or broken rules, not missing evidence. Each is also in `unsupported`.
    failing: list[str] = field(default_factory=list)

    def fail(self, item: str) -> None:
        """Record something the evidence contradicts, or a rule the tree breaks: it makes the outcome FAIL."""
        self.unsupported.append(item)
        self.failing.append(item)


class PoetryCritic:
    """Brutally honest. No scores."""

    def critique(self, root: Path, narrative: Narrative | None = None,
                 facts: Facts | None = None, collected: int | None = None) -> CriticReport:
        """Read the tree's documents against what the tree declares and what was measured.

        `collected` is a test count somebody else produced (for example from `pytest --collect-only`). With
        neither it nor `facts`, a number the README gives for its tests is reported as unverifiable.
        """
        nar = narrative or inspect_tree(Path(root))
        notes = _Notes()
        readme = _Readme(nar)
        measured = measure(facts) if facts is not None else None
        _read_readme(nar, readme, notes)
        _speak_about_measurements(facts, measured, notes)
        claimed = _check_readme_claims(nar, readme, facts, measured, notes)
        _check_against_the_tree(nar, readme, facts, collected, notes)
        not_checked = _check_requirements(nar, readme, notes)
        _check_python_versions(nar, readme, notes)
        not_checked += _check_platforms(nar, readme, notes)
        _check_dependency_versions(nar, readme, notes)
        unchecked = unchecked_mentions(nar.readme_text)
        _check_historical_as_current(nar, readme, notes)
        _check_ownership(nar, notes)
        _check_cns(nar, readme, notes)
        parse_failures = _check_parse_failures(nar, notes)
        unread = _census(nar, readme, list(notes.claims) + not_checked)
        notes.unknown.extend(clean(item) for item in nar.unknowns)
        if nar.metadata_problem:
            _check_metadata(nar, notes)

        outcome = (Outcome.FAIL if notes.failing or parse_failures else
                   Outcome.INCOMPLETE if notes.unsupported else Outcome.PASS)
        return CriticReport(
            target=nar.name,
            good_enough=outcome is Outcome.PASS,
            verdict=_VERDICTS[outcome],
            outcome=outcome,
            claims=tuple(_with_verdict(c) for c in notes.claims),
            not_checked=tuple(not_checked),
            unread=tuple(unread),
            readme_name=readme.name,
            what_is_beautiful=tuple(notes.beautiful),
            what_is_ugly=tuple(notes.ugly),
            what_is_unfinished=tuple(notes.unfinished),
            unsupported=tuple(notes.unsupported),
            unknown=tuple(notes.unknown),
            readme_test_claims=claimed,
            readme_unchecked=unchecked,
        )


_VERDICTS = {
    Outcome.FAIL: "This isn't good enough yet.",
    Outcome.INCOMPLETE: ("Not finished: some claims could not be checked in this run, and nothing found contradicts them. "
                         "This is not a pass."),
    Outcome.PASS: ("The artifact's story is consistent with what this inspection could count. "
                   "That is not a proof of the whole architecture."),
}


class _Readme:
    """The README file a finding points at, and the way from a line of the text the critic reads to a line of the file.

    The critic reads the README with line ends made LF and Burnish's own block removed; a reviewer opens the file. Each
    line number a check finds is mapped back to the file's own numbering, so it can be opened and read where it says.
    """

    def __init__(self, nar: Narrative) -> None:
        path = find_readme(Path(nar.root)) if nar.readme_exists else None
        self.name = path.name if path is not None else "README"
        self.origin: list[int] = []
        if path is not None:
            try:
                raw = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                raw = ""
            self.origin = source_line_map(raw.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n"))

    def at(self, line: int, what: str = "") -> Source:
        """The README at `line` of the text the critic read (0: the whole file)."""
        if 0 < line <= len(self.origin):
            line = self.origin[line - 1]
        return Source(self.name, line, what)

    def line_of(self, nar: Narrative, match: Optional[re.Match[str]]) -> int:
        """The line of the critic's README text that `match` (found in it) starts on, or 0."""
        return line_number(nar.readme_text, match.start()) if match else 0


def _row(notes: _Notes, kind: str, text: str, location: str, epistemic: EpistemicState, supported: bool, agreement: str,
         provenance: Provenance) -> None:
    """Record one row of the report: a finding with its provenance, whose reason is also the row's note."""
    notes.claims.append(Claim(text=text, location=location, epistemic=epistemic, supported=supported,
                              note=provenance.reason, agreement=agreement, kind=kind, provenance=provenance))


_MARKETING = re.compile(r"\b(powerful|seamless|state-of-the-art|simply works)\b", re.I)
_HONEST_KEYS = ("WHAT IT DOES NOT", "What It Does NOT", "Brutally Honest", "CLAIMS VS REALITY", "What is still ugly")


def _read_readme(nar: Narrative, readme: _Readme, notes: _Notes) -> None:
    """A missing README is the first ugliness; a brochure with no admissions is the second.

    The brochure finding is a matter of style, not a claim the tree contradicts, so it is a note under "What is still
    ugly" and never changes the outcome: a FAIL from the critic means evidence contradicts a claim or the tree breaks a
    rule. The README critic judges the same thing as `RM-LIMITS`.
    """
    if not nar.readme_exists:
        notes.ugly.append("There is no README. The book of the source is missing.")
        notes.unfinished.append("README")
        return
    honest = _has_honest_sections(nar.readme_text)
    if honest:
        notes.beautiful.append("The README already distinguishes ownership, non-goals, and honest status.")
    if _sounds_like_marketing(nar.readme_text) and not honest:
        word = _MARKETING.search(nar.readme_text) or re.search(r"pip install", nar.readme_text)
        found = (f"the brochure word \"{clean(word.group(0), 40)}\"" if word and _MARKETING.match(word.group(0))
                 else "a pip install line, and no \"does not\" anywhere")
        where = readme.at(readme.line_of(nar, word), found)
        notes.ugly.append(f"The README reads as a product brochure ({where.render()}). It does not say what is still ugly. "
                          "This is a matter of style (the README critic's RM-LIMITS) and does not change the outcome.")


def _speak_about_measurements(facts: Facts | None, measured: Measured | None, notes: _Notes) -> None:
    """Quote the suite result and Ghost's remaining findings; say plainly when none were given."""
    if measured is None:
        notes.unknown.append("No measurements were handed to the critic: the suite result and "
                             "Ghost's findings are UNKNOWN here.")
        return
    suite = measured.suite
    if suite is None:
        why = next((s for s in measured.not_run if "suite" in s), "the suite was not run")
        notes.unfinished.append(f"The suite result is unmeasured ({why}), so nothing here is "
                                "backed by an executed test.")
    elif suite.green:
        notes.beautiful.append(f"Warden ran the target's suite at the end of the loop: {describe_suite(suite)}.")
    else:
        said = f"The target's suite did not pass at the end of the loop: {describe_suite(suite)}."
        notes.ugly.append(said)
        notes.fail("a suite that is not green")
        _row(notes, "suite", "the target's suite passes", "suite", EpistemicState.ASSUMED, False, "disagrees", Provenance(
            claim="the target's suite passes", claim_at=Source(what="a rule of the critic: the suite must be green"),
            evidence=(_SUITE_SOURCE,),
            method="Read the suite result Warden handed in: green means it ran with no failures and no errors.",
            basis="direct", not_inspected=_SUITE_NOT_INSPECTED, reason=said + " A suite that is not green fails the critic."))
    for defect in measured.remaining:
        notes.ugly.append(f"Ghost still reports {clean(defect.identity)}: {clean(defect.summary)}")
    notes.unknown.append("Finished means the loop had no proposals left, not that Ghost is silent.")


_SUITE_SOURCE = Source(what="the suite result Warden handed in (its passed, failed, errored, skipped and expected-failure "
                             "totals; not a file)")
_SUITE_NOT_INSPECTED = ("which tests ran or failed: Warden hands in totals, not names",
                        "the tests themselves: Burnish runs and counts none")
_JUDGE_METHOD = ("Compared the README's claim with the suite result Warden measured: a bare count must equal the tests that "
                 "passed or every test run; a count said to pass must equal the tests that passed, or every test run when "
                 "the only others were skipped (unless the README says none were); an 'at least' figure must not exceed "
                 "the tests that passed; 'all pass' needs a run with no failures and no errors.")


def _check_readme_claims(nar: Narrative, readme: _Readme, facts: Facts | None, measured: Measured | None,
                         notes: _Notes) -> int:
    """Check the README's own test counts and absolutes against the measured suite. It only reports; it never rewrites.

    Returns how many test-count claims the prose makes.
    """
    claims = test_claims(nar.readme_text)
    suite = measured.suite if measured is not None else None
    for claim in claims:
        agrees, sentence = judge(claim, suite)
        states = ((EpistemicState.VERIFIED, "agrees") if agrees else
                  (EpistemicState.ASSUMED, "disagrees")) if suite else (EpistemicState.UNKNOWN, "unmeasured")
        what = ("all tests pass" if claim.kind == "green" else
                f"count {claim.number}" + (", says passing" if claim.kind == "passing" else ""))
        if suite is not None:
            provenance = Provenance(claim=f'"{claim.text}"', claim_at=readme.at(claim.line), evidence=(_SUITE_SOURCE,),
                                    method=_JUDGE_METHOD, basis="direct", not_inspected=_SUITE_NOT_INSPECTED,
                                    reason=sentence)
        else:
            looked = ("no measurements were handed to the critic" if facts is None else
                      "the measurements handed in hold no suite result, or the suite did not run")
            provenance = Provenance(claim=f'"{claim.text}"', claim_at=readme.at(claim.line), evidence=(),
                                    method=f"Looked for the suite result Warden hands in: {looked}.", basis="none",
                                    not_inspected=("the suite itself: Burnish counts and runs no tests",), reason=sentence)
        notes.claims.append(Claim(text=claim.text, location="README", epistemic=states[0], supported=agrees,
                                  note=sentence, agreement=states[1], label=f"README claim ({what})", kind="tests",
                                  provenance=provenance))
        if suite and not agrees:
            notes.fail(sentence)
        elif not suite:
            notes.unknown.append(sentence)
    for phrase, line in absolutes_at(nar.readme_text):
        note = "claim not backed by any measurement in this run"
        notes.claims.append(Claim(text=phrase, location="README", epistemic=EpistemicState.UNKNOWN, supported=False,
                                  note=note, kind="absolute", provenance=Provenance(
                                      claim=f'"{phrase}"', claim_at=readme.at(line), evidence=(),
                                      method=_ABSOLUTE_METHOD,
                                      basis="none",
                                      not_inspected=("anything that could back an absolute: no coverage report, bug tracker "
                                                     "or release record is read",),
                                      reason=note)))
        notes.unsupported.append(f"'{phrase}': {note}")
    return len(claims)


_ABSOLUTE_METHOD = ("Matched the README prose against a fixed list of absolute phrases (" + ", ".join(ABSOLUTES) + "; a "
                    "space before the % sign, or a word such as test or line before coverage, is read the same), leaving "
                    "out denials, goals and figures scoped to a part.")


def _with_verdict(claim: Claim) -> Claim:
    """The row with its verdict state filled in from what it already says, unless a check set one."""
    if claim.verdict is not None:
        return claim
    return replace(claim, verdict=verdict_of_row(claim.supported, claim.agreement, claim.provenance))


def _check_requirements(nar: Narrative, readme: _Readme, notes: _Notes) -> list[Claim]:
    """Claims that the program needs, or runs without, a package, judged by what its entry points load.

    EVIDENCE_CONTRADICTS makes the outcome FAIL and EVIDENCE_INSUFFICIENT makes it INCOMPLETE. A claim about one part, which
    no check maps to the code, is NOT_CHECKED: it is returned to be listed, and changes no outcome.
    """
    if not nar.readme_exists:
        return []
    reading = read_tree(Path(nar.root), nar.name)
    if not reading.names:
        return []
    not_checked: list[Claim] = []
    seen: set[tuple[str, bool, str, int]] = set()
    for piece in pieces(nar.readme_text):
        for claim in requirement_claims(piece, reading.names, nar.name):
            key = (claim.package, claim.needs, claim.scope, claim.line)
            if key in seen:
                continue
            seen.add(key)
            verdict = judge_requirement(claim, reading)
            provenance = replace(verdict.provenance, claim_at=readme.at(claim.line))
            verdict = Verdict(verdict.state, provenance)
            supported = verdict.state is State.EVIDENCE_SUPPORTS
            agreement = {State.EVIDENCE_SUPPORTS: "agrees", State.EVIDENCE_CONTRADICTS: "disagrees"}.get(
                verdict.state, "unconfirmed")
            epistemic = (EpistemicState.VERIFIED if supported else
                         EpistemicState.ASSUMED if verdict.state is State.EVIDENCE_CONTRADICTS else EpistemicState.UNKNOWN)
            row = Claim(text=claim.words, location="README", epistemic=epistemic, supported=supported,
                        note=provenance.reason, agreement=agreement, label=f"README claim (requires: {claim.normal})",
                        kind="requires", provenance=provenance, verdict=verdict)
            if verdict.state is State.NOT_CHECKED:
                not_checked.append(row)
                continue
            notes.claims.append(row)
            if verdict.state is State.EVIDENCE_CONTRADICTS:
                notes.fail(provenance.reason)
            elif verdict.state is State.EVIDENCE_INSUFFICIENT:
                notes.unsupported.append(provenance.reason)
    return not_checked


def _check_python_versions(nar: Narrative, readme: _Readme, notes: _Notes) -> None:
    """Claims about the Python versions the program works on or is tested on (see `burnish.verify.pyversion`).

    EVIDENCE_CONTRADICTS (pip refuses a version the README says it works on) makes the outcome FAIL; EVIDENCE_INSUFFICIENT
    makes it INCOMPLETE.
    """
    if not nar.readme_exists:
        return
    evidence = read_versions(Path(nar.root))
    seen: set[tuple[int, str]] = set()
    for piece in pieces(nar.readme_text):
        for claim in version_claims(piece):
            if (claim.line, claim.normal) in seen:
                continue
            seen.add((claim.line, claim.normal))
            verdict = judge_version(claim, evidence)
            provenance = replace(verdict.provenance, claim_at=readme.at(claim.line))
            verdict = Verdict(verdict.state, provenance)
            supported = verdict.state is State.EVIDENCE_SUPPORTS
            agreement = {State.EVIDENCE_SUPPORTS: "agrees", State.EVIDENCE_CONTRADICTS: "disagrees"}.get(
                verdict.state, "unconfirmed")
            epistemic = (EpistemicState.VERIFIED if supported else
                         EpistemicState.ASSUMED if verdict.state is State.EVIDENCE_CONTRADICTS else EpistemicState.UNKNOWN)
            notes.claims.append(Claim(text=claim.words, location="README", epistemic=epistemic, supported=supported,
                                      note=provenance.reason, agreement=agreement,
                                      label=f"README claim (python-version: {claim.normal})", kind="python-version",
                                      provenance=provenance, verdict=verdict))
            if verdict.state is State.EVIDENCE_CONTRADICTS:
                notes.fail(provenance.reason)
            elif verdict.state is State.EVIDENCE_INSUFFICIENT:
                notes.unsupported.append(provenance.reason)


def _check_platforms(nar: Narrative, readme: _Readme, notes: _Notes) -> list[Claim]:
    """Claims about the systems the whole program runs on (see `burnish.verify.platform`).

    EVIDENCE_CONTRADICTS (the README says both that it runs on a system and that it does not) makes the outcome FAIL, and
    EVIDENCE_INSUFFICIENT makes it INCOMPLETE. A denial on its own is NOT_CHECKED: it is returned to be listed, and changes
    no outcome.
    """
    if not nar.readme_exists:
        return []
    evidence = read_platforms(Path(nar.root))
    claims = []
    seen: set[tuple[int, str]] = set()
    for piece in pieces(nar.readme_text):
        for claim in platform_claims(piece, nar.name):
            if (claim.line, claim.normal) not in seen:
                seen.add((claim.line, claim.normal))
                claims.append(claim)
    clashing = clashes(claims)
    not_checked: list[Claim] = []
    for i, claim in enumerate(claims):
        if i in clashing:
            verdict = judge_clash(claim, clashing[i], readme.name, readme.at)
        else:
            verdict = judge_platform(claim, evidence)
        provenance = replace(verdict.provenance, claim_at=readme.at(claim.line))
        verdict = Verdict(verdict.state, provenance)
        supported = verdict.state is State.EVIDENCE_SUPPORTS
        agreement = {State.EVIDENCE_SUPPORTS: "agrees", State.EVIDENCE_CONTRADICTS: "disagrees"}.get(
            verdict.state, "unconfirmed")
        epistemic = (EpistemicState.VERIFIED if supported else
                     EpistemicState.ASSUMED if verdict.state is State.EVIDENCE_CONTRADICTS else EpistemicState.UNKNOWN)
        row = Claim(text=claim.words, location="README", epistemic=epistemic, supported=supported, note=provenance.reason,
                    agreement=agreement, label=f"README claim (platform: {claim.normal})", kind="platform",
                    provenance=provenance, verdict=verdict)
        if verdict.state is State.NOT_CHECKED:
            not_checked.append(row)
            continue
        notes.claims.append(row)
        if verdict.state is State.EVIDENCE_CONTRADICTS:
            notes.fail(provenance.reason)
        elif verdict.state is State.EVIDENCE_INSUFFICIENT:
            notes.unsupported.append(provenance.reason)
    return not_checked


def _check_dependency_versions(nar: Narrative, readme: _Readme, notes: _Notes) -> None:
    """Claims about the version of a package the program depends on (see `burnish.verify.dependencies`).

    EVIDENCE_CONTRADICTS (a README pin or floor the declared range rules out) makes the outcome FAIL, and
    EVIDENCE_INSUFFICIENT makes it INCOMPLETE. A package nothing shows is not judged: its sentence stays on the census.
    """
    if not nar.readme_exists:
        return
    evidence = read_dependencies(Path(nar.root))
    if not evidence.readable:
        return
    seen: set[tuple[int, str]] = set()
    for piece in pieces(nar.readme_text):
        for claim in dependency_claims(piece, nar.name):
            if (claim.line, claim.normal) in seen or not evidence.knows(claim.name):
                continue
            seen.add((claim.line, claim.normal))
            verdict = judge_dependency(claim, evidence)
            provenance = replace(verdict.provenance, claim_at=readme.at(claim.line))
            verdict = Verdict(verdict.state, provenance)
            supported = verdict.state is State.EVIDENCE_SUPPORTS
            agreement = {State.EVIDENCE_SUPPORTS: "agrees", State.EVIDENCE_CONTRADICTS: "disagrees"}.get(
                verdict.state, "unconfirmed")
            epistemic = (EpistemicState.VERIFIED if supported else
                         EpistemicState.ASSUMED if verdict.state is State.EVIDENCE_CONTRADICTS else EpistemicState.UNKNOWN)
            notes.claims.append(Claim(text=claim.words, location="README", epistemic=epistemic, supported=supported,
                                      note=provenance.reason, agreement=agreement,
                                      label=f"README claim (dependency: {claim.normal})", kind="dependency",
                                      provenance=provenance, verdict=verdict))
            if verdict.state is State.EVIDENCE_CONTRADICTS:
                notes.fail(provenance.reason)
            elif verdict.state is State.EVIDENCE_INSUFFICIENT:
                notes.unsupported.append(provenance.reason)


#: The census classes a check already reads, by the kind of row that check makes. A row of that kind on a line of the
#: sentence means the sentence was read for that class; every other class of the same sentence is still unread.
_READ_BY = {"coverage": frozenset({"absolute"}), "security": frozenset({"absolute"}),
            "python-version": frozenset({"python-version"}), "platform": frozenset({"platform"}),
            "dependency": frozenset({"dependency"})}


#: The checks whose rows hold the clause they read, so a row takes off the census only the sentence holding that clause;
#: another sentence on the same line (a bullet written as one long line) stays listed. Other rows take off the line.
_BY_SENTENCE = frozenset({"python-version", "platform", "dependency"})


def _plain(text: str) -> str:
    """Text as compared for the census: asides and quotations removed, spaces collapsed, lower case."""
    return " ".join(_QUOTED_WORDS.sub(" ", re.sub(r"\([^()]*\)", " ", text)).split()).lower()


def _taken(rows: list[tuple[int, str]], kind: str, lines: set[int], sentence: str) -> bool:
    """True when a row of `kind` read this sentence: on one of its lines and, for `_BY_SENTENCE` kinds, inside it."""
    return any(line in lines and (kind not in _BY_SENTENCE or bool(text and text in sentence)) for line, text in rows)


def _census(nar: Narrative, readme: _Readme, rows: list[Claim]) -> list[Mention]:
    """The claim-like README sentences no check read, each class a check read taken off, with README file lines."""
    if not nar.readme_exists:
        return []
    read: dict[str, list[tuple[int, str]]] = {}
    for row in rows:
        if row.provenance is not None and row.provenance.claim_at.path == readme.name:
            read.setdefault(row.kind, []).append((row.provenance.claim_at.line, _plain(row.text)))
    out = []
    for mention in claim_like(nar.readme_text):
        lines = {readme.at(n).line for n in range(mention.line, mention.end + 1)}
        sentence = _plain(mention.text or mention.words)
        kinds = tuple(k for k in mention.kinds
                      if not any(_taken(read.get(kind, []), kind, lines, sentence) for kind in _READ_BY.get(k, frozenset())))
        if kinds:
            out.append(replace(mention, kinds=kinds, line=readme.at(mention.line).line, end=readme.at(mention.end).line))
    return out


def _located(drift: Drift, readme: _Readme) -> Provenance:
    """The drift's provenance with its README line made a line of the README file."""
    assert drift.provenance is not None, f"a {drift.kind} drift without provenance"
    return replace(drift.provenance, claim_at=readme.at(drift.line))


def _check_against_the_tree(nar: Narrative, readme: _Readme, facts: Facts | None, collected: int | None,
                            notes: _Notes) -> None:
    """A pin, a dependency list or a test count the README states and the tree contradicts or cannot back."""
    drifts: list[Drift] = check_tree_claims(Path(nar.root), nar.readme_text)
    if facts is None:   # with facts, Warden's measured suite judges the counts instead
        drifts += check_test_claims(nar.readme_text, collected)
    for drift in drifts:
        if drift.verdict != "unverifiable":
            state = EpistemicState.UNKNOWN if drift.verdict in ("unchecked", "unconfirmed") else EpistemicState.ASSUMED
            notes.claims.append(Claim(text=drift.claim, location="README", epistemic=state, supported=False,
                                      note=drift.problem, agreement=drift.verdict, label=f"README claim ({drift.kind})",
                                      kind=drift.kind, provenance=_located(drift, readme)))
        else:   # the count already has its "unmeasured" row from the claim reader: it gets this, fuller, provenance
            _reprove(notes, drift, readme)
        if drift.verdict == "disagrees":
            notes.fail(drift.problem)
        else:   # unverifiable, unchecked or unconfirmed: the evidence was not there, nothing contradicts the claim
            notes.unsupported.append(drift.problem)
    for held in claims_held_by_extras(Path(nar.root), nar.readme_text):
        notes.claims.append(Claim(text=held.claim, location="README", epistemic=EpistemicState.VERIFIED, supported=True,
                                  note=held.problem, agreement="holds for an optional dependency only",
                                  label=f"README claim ({held.kind})", kind=held.kind, provenance=_located(held, readme)))


def _reprove(notes: _Notes, drift: Drift, readme: _Readme) -> None:
    """Give the claim reader's row for an unverifiable count the drift's provenance, which knows about --collected."""
    provenance = _located(drift, readme)
    for index, row in enumerate(notes.claims):
        if row.kind == "tests" and row.agreement == "unmeasured" and row.provenance is not None \
                and row.provenance.claim_at == provenance.claim_at and row.text == drift.claim:
            notes.claims[index] = replace(row, provenance=replace(provenance, reason=f"{row.note} {drift.problem}"))
            return


def _check_historical_as_current(nar: Narrative, readme: _Readme, notes: _Notes) -> None:
    """A README that teaches installation as if current, in a tree that knows it is retired."""
    install = re.search(r"\bpip install\b", nar.readme_text)
    living = bool(install) and bool(re.search(r"\bUsage\b", nar.readme_text))
    archived = bool(re.search(r"\b(ARCHIVED|Retired|superseded|historical reconstruction)\b",
                              nar.readme_text, re.I))
    hint = _github_archive_hint(nar) if living and not archived else None
    if hint is not None:
        said = ("The README teaches installation and usage as if this were the "
                "current home of the design, without saying it is historical.")
        notes.ugly.append(said)
        notes.fail("living-product README on a superseded artifact")
        _row(notes, "history", "the README is the current home of the design", "README", EpistemicState.ASSUMED, False,
             "disagrees", Provenance(
                 claim="the README is the current home of the design (it teaches pip install and Usage)",
                 claim_at=readme.at(readme.line_of(nar, install)),
                 evidence=(readme.at(readme.line_of(nar, install), "a pip install line, with a Usage section"), hint),
                 method=("Looked in the README for a pip install line and the word Usage with no word saying it is "
                         "archived, retired, superseded or a historical reconstruction, and in PROVENANCE.md, "
                         "ARCHITECTURE.md and STACK.md for a word saying the tree is retired, vendored, superseded or "
                         "archived."),
                 basis="inferred",
                 not_inspected=("whether GitHub marks the repository archived: nothing is fetched",
                                "what the matched word refers to: a mention of retiring something else counts too"),
                 reason=said + " A living-product README on a superseded tree fails the critic."))


def _check_ownership(nar: Narrative, notes: _Notes) -> None:
    if nar.owns:
        notes.beautiful.append("At least one module states ownership in its own voice.")
    else:
        notes.unfinished.append("No module states WHAT IT OWNS in the first screen of prose.")


_CNS_MENTION = re.compile(r"\b(?:from cns|import cns|cns\.gate|cns\.graph)\b")


def _check_cns(nar: Narrative, readme: _Readme, notes: _Notes) -> None:
    """A CNS mention is a fact about the text, not proof of a correct seam."""
    if not nar.cns_mentioned:
        return
    note = "A CNS mention is not proof of a correct seam. Subject binding is UNKNOWN until inspected."
    evidence = [Source(clean(m.path), m.cns_line, "mentions CNS") for m in nar.modules if m.cns_import][:5]
    in_readme = _CNS_MENTION.search(nar.readme_text)
    if in_readme:
        evidence.append(readme.at(readme.line_of(nar, in_readme), "mentions CNS"))
    shown = sum(1 for m in nar.modules if m.cns_import)
    notes.claims.append(Claim(
        text="CNS is referenced",
        location="tree",
        epistemic=EpistemicState.IMPLEMENTED,
        supported=True,
        note=note,
        kind="cns",
        provenance=Provenance(
            claim="CNS is referenced", claim_at=Source(what="read from the tree, not a sentence of the README"),
            evidence=tuple(evidence),
            method="Searched the Python files and the README for from cns, import cns, cns.gate or cns.graph.",
            basis="direct",
            not_inspected=("whether the code uses CNS correctly: the seam, subject binding and digest were not inspected",)
            + ((f"{shown - 5} more file(s) that mention CNS, not listed",) if shown > 5 else ()),
            reason=note),
    ))
    notes.unknown.append("Whether any CNS digest here is the CNS canonical digest.")


def _check_metadata(nar: Narrative, notes: _Notes) -> None:
    """A pyproject.toml that is there and cannot be read: listed as UNKNOWN, and as a row a reviewer can open.

    It makes the outcome INCOMPLETE even when the README makes no pin or dependency claim: the tree's own metadata was not
    read, so this run cannot say the tree is consistent. Nothing is contradicted, so it is not a FAIL.
    """
    said = (f"{nar.metadata_problem}: the name, version and description were read line by line and may be wrong or "
            "incomplete, and no pin or dependency was checked.")
    notes.unknown.append(said)
    notes.unsupported.append(f"{nar.metadata_problem}, so the tree's metadata could not be checked; fix it and run the "
                             "critic again.")
    _, line = pyproject_problem_at(Path(nar.root))
    _row(notes, "metadata", "pyproject.toml can be read", "pyproject.toml", EpistemicState.UNKNOWN, False, "unchecked",
         Provenance(claim="pyproject.toml can be read as TOML", claim_at=Source("pyproject.toml"),
                    evidence=(Source("pyproject.toml", line, str(nar.metadata_problem)),),
                    method="Parsed pyproject.toml with Python's tomllib (after reading it as UTF-8).", basis="direct",
                    not_inspected=("every pin and dependency pyproject.toml declares",
                                   "the name, version and description as TOML would give them: they were read line by "
                                   "line instead"),
                    reason=said + " With metadata that could not be read, the critic ends INCOMPLETE, never PASS."))


def _check_parse_failures(nar: Narrative, notes: _Notes) -> list[str]:
    """A file that cannot be parsed is reported, never skipped; silence would read as clean."""
    broken = [m for m in nar.modules if m.purpose == "(unparseable)"]
    for module in broken:
        path = clean(module.path)
        said = f"{path} could not be parsed. Structural detectors cannot speak for it."
        notes.ugly.append(said)
        notes.unfinished.append(path)
        _row(notes, "parse", f"{path} can be parsed", path, EpistemicState.ASSUMED, False, "disagrees", Provenance(
            claim=f"{path} is Python the detectors can read", claim_at=Source(path),
            evidence=(Source(path, module.parse_error_line, clean(module.parse_error or "the parser refused it")),),
            method="Parsed the file with Python's own parser (ast.parse), reading it as UTF-8.", basis="direct",
            not_inspected=("everything in this file: no detector, import scan or ownership check could read it",),
            reason=said + " A file that does not parse fails the critic."))
    return [m.path for m in broken]


def _has_honest_sections(text: str) -> bool:
    return sum(1 for k in _HONEST_KEYS if k in text) >= 2


def _sounds_like_marketing(text: str) -> bool:
    return bool(_MARKETING.search(text)) or (
        "pip install" in text and "does NOT" not in text and "does not" not in text.lower()
    )


def _github_archive_hint(nar: Narrative) -> Optional[Source]:
    """Local signal that the tree itself already knows it is historical: where it is, or None.

    We do not fetch GitHub. PROVENANCE.md or ARCHITECTURE.md mentioning
    retirement / vendoring is enough.
    """
    root = Path(nar.root)
    for name in ("PROVENANCE.md", "ARCHITECTURE.md", "STACK.md"):
        p = root / name
        if p.is_file():
            t = p.read_text(encoding="utf-8", errors="replace")
            word = re.search(r"retired|vendored|superseded|archived", t, re.I)
            if word:
                return Source(name, line_number(t, word.start()), f'says "{word.group(0)}"')
    return None
