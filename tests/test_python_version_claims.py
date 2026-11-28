"""Campaign 2, part 3: Python version claims against requires-python, the classifiers and the CI matrix.

The owner's rulings these tests hold:

  * requires-python is what pip enforces, and it is the only source that may contradict a claim. The classifiers and the
    CI matrix can only support one; a version missing from them leaves the claim EVIDENCE_INSUFFICIENT, never false.
  * Choice A (Nov 27): "Python 3.11 or newer" states a minimum. It is supported when requires-python allows exactly the
    versions it names, and contradicted when requires-python refuses any of them, a cap below the open end included.
  * A sentence the checker reads drops off the census for the python-version class.

Written failing first, before `burnish.verify.pyversion` existed.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from burnish.critic import Claim, CriticReport, Outcome, PoetryCritic
from burnish.verify.verdict import State

ROOT = Path(__file__).resolve().parent.parent


def _tree(tmp_path: Path, readme: str, requires: Optional[str] = ">=3.11", classifiers: tuple[str, ...] = (),
          ci: Optional[str] = None) -> Path:
    tmp_path.mkdir(parents=True, exist_ok=True)
    lines = ['[project]', 'name = "demo"', 'version = "1"', 'dependencies = []']
    if requires is not None:
        lines.append(f'requires-python = "{requires}"')
    if classifiers:
        lines.append("classifiers = [" + ", ".join(f'"Programming Language :: Python :: {c}"' for c in classifiers) + "]")
    lines += ['[project.scripts]', 'demo = "demo.cli:run"']
    (tmp_path / "pyproject.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "__init__.py").write_text('"""Demo."""\n', encoding="utf-8")
    (tmp_path / "demo" / "cli.py").write_text('"""Cli."""\n\n\ndef run():\n    return 0\n', encoding="utf-8")
    if ci is not None:
        (tmp_path / ".github" / "workflows").mkdir(parents=True)
        (tmp_path / ".github" / "workflows" / "ci.yml").write_text(ci, encoding="utf-8")
    (tmp_path / "README.md").write_text("# demo\n\nA small tool.\n\n" + readme + "\n", encoding="utf-8")
    return tmp_path


def _matrix(*versions: str) -> str:
    return "jobs:\n  t:\n    strategy:\n      matrix:\n        python-version: [" + ", ".join(versions) + "]\n"


def _rows(report: CriticReport) -> list[Claim]:
    return [r for r in report.claims if r.kind == "python-version"]


def _state(report: CriticReport) -> list[State]:
    return [r.verdict.state for r in _rows(report) if r.verdict is not None]


def _critic(path: Path) -> CriticReport:
    return PoetryCritic().critique(path)


# ---------------------------------------------------------------- the three targets the handoff names

def test_a_floor_below_requires_python_is_contradicted(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Works on Python 3.9 or newer."))
    assert _state(report) == [State.EVIDENCE_CONTRADICTS]
    assert report.outcome is Outcome.FAIL
    (row,) = _rows(report)
    assert row.provenance is not None
    assert row.provenance.claim_at.line == 5
    assert any(e.path == "pyproject.toml" and "requires-python" in e.what for e in row.provenance.evidence)
    assert "3.9" in row.provenance.reason and ">=3.11" in row.provenance.reason
    assert row.provenance.basis == "inferred"


def test_tested_on_a_version_ci_does_not_run_is_insufficient_never_false(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Tested on Python 3.13.", ci=_matrix('"3.11"', '"3.12"')))
    assert _state(report) == [State.EVIDENCE_INSUFFICIENT]
    assert report.outcome is Outcome.INCOMPLETE


def test_burnish_own_line_44_is_supported_and_leaves_the_census():
    report = _critic(ROOT)
    rows = [r for r in _rows(report) if r.provenance is not None and r.provenance.claim_at.line == 44]
    assert rows and all(r.verdict is not None and r.verdict.state is State.EVIDENCE_SUPPORTS for r in rows)
    assert report.outcome is Outcome.PASS
    line_44 = [m for m in report.unread if m.line == 44]
    assert line_44 and all("python-version" not in m.kinds for m in line_44)
    assert all("platform" in m.kinds for m in line_44)   # the platform half is still unread


def test_burnish_own_record_of_what_was_not_run_is_not_read_as_a_claim():
    report = _critic(ROOT)
    assert not [r for r in _rows(report) if r.provenance is not None and r.provenance.claim_at.line == 30]
    assert [m for m in report.unread if m.line == 30 and "python-version" in m.kinds]


# ---------------------------------------------------------------- minimums, ranges and lists (choice A)

def test_a_floor_equal_to_requires_python_is_supported(tmp_path: Path):
    for n, sentence in enumerate(("Works on Python 3.11 or newer.", "Python 3.11+ is supported.", "Requires Python >= 3.11.",
                     "Python 3.11 or newer is required.", "It needs Python 3.11 or later.")):
        report = _critic(_tree(tmp_path / str(n), sentence))
        assert _state(report) == [State.EVIDENCE_SUPPORTS], sentence


def test_requires_with_greater_or_equal_below_the_floor_is_contradicted(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path, "Requires Python >= 3.9."))) == [State.EVIDENCE_CONTRADICTS]


def test_a_cap_below_the_open_end_contradicts(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Python 3.11+ is supported.", requires=">=3.11,<3.13"))
    assert _state(report) == [State.EVIDENCE_CONTRADICTS]
    (row,) = _rows(report)
    assert row.provenance is not None and "3.13" in row.provenance.reason


def test_a_cap_outside_python_3_does_not_contradict(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path, "Works on Python 3.11 or newer.", requires=">=3.11,<4"))) == [
        State.EVIDENCE_SUPPORTS]


def test_a_readme_minimum_stricter_than_pip_is_insufficient_not_false(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path, "Requires Python 3.12 or newer."))) == [State.EVIDENCE_INSUFFICIENT]


def test_a_range_matching_requires_python_is_supported_and_one_outside_is_contradicted(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path / "a", "Supports Python 3.11 to 3.13.", requires=">=3.11,<3.14"))) == [
        State.EVIDENCE_SUPPORTS]
    assert _state(_critic(_tree(tmp_path / "b", "Supports Python 3.11-3.13.", requires=">=3.12"))) == [
        State.EVIDENCE_CONTRADICTS]


def test_named_versions_are_supported_by_the_classifiers_or_ci_and_never_contradicted_by_their_absence(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path / "a", "Works on Python 3.12.", classifiers=("3.12",)))) == [
        State.EVIDENCE_SUPPORTS]
    assert _state(_critic(_tree(tmp_path / "b", "Works on Python 3.12.", ci=_matrix('"3.12"')))) == [
        State.EVIDENCE_SUPPORTS]
    assert _state(_critic(_tree(tmp_path / "c", "Works on Python 3.12."))) == [State.EVIDENCE_INSUFFICIENT]


def test_without_requires_python_nothing_is_contradicted(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Works on Python 3.9 or newer.", requires=None))
    assert _state(report) == [State.EVIDENCE_INSUFFICIENT]
    (row,) = _rows(report)
    assert row.provenance is not None and row.provenance.basis == "none"


def test_a_requires_python_that_cannot_be_read_contradicts_nothing(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path, "Works on Python 3.9 or newer.", requires="===3.11"))) == [
        State.EVIDENCE_INSUFFICIENT]


# ---------------------------------------------------------------- denials

def test_a_denial_requires_python_excludes_is_supported(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path, "Python 2 is not supported."))) == [State.EVIDENCE_SUPPORTS]


def test_a_denial_is_never_contradicted(tmp_path: Path):
    """pip allowing 3.12 does not show the author supports it."""
    assert _state(_critic(_tree(tmp_path, "Python 3.12 is not supported."))) == [State.EVIDENCE_INSUFFICIENT]


# ---------------------------------------------------------------- the CI matrix

def test_ci_lists_every_version_a_tested_claim_names(tmp_path: Path):
    report = _critic(_tree(tmp_path, "CI tests Python 3.11, 3.12 and 3.13.", ci=_matrix('"3.11"', '"3.12"', '"3.13"')))
    assert _state(report) == [State.EVIDENCE_SUPPORTS]
    (row,) = _rows(report)
    assert row.provenance is not None
    assert any(e.path == ".github/workflows/ci.yml" for e in row.provenance.evidence)


def test_an_unquoted_3_10_in_ci_is_the_number_3_1_and_supports_nothing(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path / "a", "Tested on Python 3.10.", requires=">=3.10", ci=_matrix("3.10")))) == [
        State.EVIDENCE_INSUFFICIENT]
    assert _state(_critic(_tree(tmp_path / "b", "Tested on Python 3.10.", requires=">=3.10", ci=_matrix('"3.10"')))) == [
        State.EVIDENCE_SUPPORTS]


def test_a_block_list_and_an_include_in_ci_are_read_and_an_exclude_is_not(tmp_path: Path):
    ci = ("jobs:\n  t:\n    strategy:\n      matrix:\n        python-version:\n          - '3.11'\n"
          "        include:\n          - python-version: '3.12'\n        exclude:\n          - python-version: '3.13'\n")
    assert _state(_critic(_tree(tmp_path / "a", "Tested on Python 3.11 and 3.12.", ci=ci))) == [State.EVIDENCE_SUPPORTS]
    assert _state(_critic(_tree(tmp_path / "b", "Tested on Python 3.13.", ci=ci))) == [State.EVIDENCE_INSUFFICIENT]


def test_an_open_ended_tested_claim_cannot_be_covered_by_a_list(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path, "Tested on Python 3.11 and newer.", ci=_matrix('"3.11"', '"3.12"')))) == [
        State.EVIDENCE_INSUFFICIENT]


# ---------------------------------------------------------------- what is not a claim

def test_sentences_that_make_no_version_claim_now_are_not_read(tmp_path: Path):
    sentences = [
        "Before 0.3, it ran on Python 3.8.",                     # history
        "In 2024 it supported Python 3.9.",                      # dated
        "We plan to support Python 3.9.",                        # a wish
        'An old note said "works on Python 3.6".',               # a quotation
        "The old README claimed it works on Python 3.7.",        # reported speech
        "Works on Python 3.",                                    # a major version alone says nothing pip can refuse
        "Not tested on Python 3.14.",                            # a record of what was not done
        "Not run: CI on GitHub, Python 3.9 and 3.10, the Rust jobs.",
        "Python 3.11 with CNS 3.2 is the pair we use.",          # 3.2 belongs to CNS
        "| Python | 3.9 |",                                       # a table, read one cell at a time
        "> It works on Python 3.6.",                              # a blockquote
        "## Python 3.9",                                          # a heading
        "If you are on Python 3.9, use version 0.4.",            # a condition
        "Upgrading from Python 3.9? See the notes.",             # a question
        "Use pyenv to install Python 3.9 for the other tool.",   # about Python itself, not the program
        "Our docs build on Python 3.9.",                         # not a verb this reader takes
        "Python 3.10 is end-of-life; use 3.11 or newer.",        # a withdrawn version is a denial, never false
    ]
    report = _critic(_tree(tmp_path, "\n\n".join(sentences)))
    assert [r.text for r in _rows(report) if r.verdict is not None and r.verdict.state is State.EVIDENCE_CONTRADICTS] == []
    assert [r.label for r in _rows(report) if any(v in r.label for v in ("3.2", "3.6", "3.8", "3.9", "3.14"))] == []


def test_the_sentence_read_drops_off_the_census_and_others_stay(tmp_path: Path):
    readme = "Works on Python 3.11 or newer.\n\nWe plan to support Python 3.9 soon, it runs fast."
    report = _critic(_tree(tmp_path, readme))
    assert all("python-version" not in m.kinds for m in report.unread if m.line == 5)


# ---------------------------------------------------------------- provenance

def test_every_verdict_says_pip_enforcement_does_not_show_the_program_works(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Works on Python 3.11 or newer."))
    (row,) = _rows(report)
    assert row.provenance is not None and row.verdict is not None
    assert "requires-python" in row.provenance.method
    assert any("works" in item for item in row.provenance.not_inspected)
    assert row.verdict.trail == (State.CLAIM_IDENTIFIED, State.EVIDENCE_FOUND, State.EVIDENCE_SUPPORTS)
    assert "python-version" in row.label


# ---------------------------------------------------------------- badges

def test_a_badge_is_read_on_its_own_line(tmp_path: Path):
    readme = ("[![CI](https://example.org/ci.svg)](https://example.org/ci)\n"
              "[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](pyproject.toml)")
    report = _critic(_tree(tmp_path, readme))
    assert _state(report) == [State.EVIDENCE_CONTRADICTS]
    (row,) = _rows(report)
    assert row.provenance is not None and row.provenance.claim_at.line == 6
    assert row.text == "Python 3.9+"
