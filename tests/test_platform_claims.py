"""Campaign 2, part 4: platform claims against the CI matrix and the operating-system classifiers.

The owner's rulings these tests hold:

  * The CI matrix (runs-on and its matrix values in .github/workflows) and the Operating System classifiers can only
    support a platform claim. A platform missing from them leaves the claim EVIDENCE_INSUFFICIENT, never false.
  * Choice A (Nov 28): a README that contradicts itself is CONTRADICTED. "Runs on Linux, macOS and Windows" and "Windows
    is not supported", both current and both about the whole program, contradict each other; the evidence is the two
    README lines, the basis "inferred", and the verdict names both lines without guessing which one is wrong.
  * Only sentences about the same subject clash: "CI runs on Windows" and "`finish` does not run on Windows" are both true.
  * A sentence the checker reads drops off the census for the platform class.

Written failing first, before `burnish.verify.platform` existed.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from burnish.critic import Claim, CriticReport, Outcome, PoetryCritic
from burnish.verify.verdict import State

ROOT = Path(__file__).resolve().parent.parent

_RUNS_THE_PROJECT = "      - run: pip install -e .\n      - run: pytest -q\n"


def _tree(tmp_path: Path, readme: str, classifiers: tuple[str, ...] = (), ci: Optional[str] = None) -> Path:
    tmp_path.mkdir(parents=True, exist_ok=True)
    lines = ["[project]", 'name = "demo"', 'version = "1"', "dependencies = []", 'requires-python = ">=3.11"']
    if classifiers:
        lines.append("classifiers = [" + ", ".join(f'"Operating System :: {c}"' for c in classifiers) + "]")
    lines += ["[project.scripts]", 'demo = "demo.cli:run"']
    (tmp_path / "pyproject.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "__init__.py").write_text('"""Demo."""\n', encoding="utf-8")
    (tmp_path / "demo" / "cli.py").write_text('"""Cli."""\n\n\ndef run():\n    return 0\n', encoding="utf-8")
    if ci is not None:
        (tmp_path / ".github" / "workflows").mkdir(parents=True)
        (tmp_path / ".github" / "workflows" / "ci.yml").write_text(ci, encoding="utf-8")
    (tmp_path / "README.md").write_text("# demo\n\nA small tool.\n\n" + readme + "\n", encoding="utf-8")
    return tmp_path


def _matrix(*labels: str, steps: str = _RUNS_THE_PROJECT) -> str:
    return (
        "jobs:\n  test:\n    runs-on: ${{ matrix.os }}\n    strategy:\n      matrix:\n        os: ["
        + ", ".join(labels)
        + "]\n    steps:\n"
        + steps
    )


def _job(label: str, steps: str = _RUNS_THE_PROJECT, extra: str = "") -> str:
    return f"jobs:\n  test:\n    runs-on: {label}\n{extra}    steps:\n{steps}"


def _rows(report: CriticReport) -> list[Claim]:
    return [r for r in report.claims if r.kind == "platform"]


def _state(report: CriticReport) -> list[State]:
    return [r.verdict.state for r in _rows(report) if r.verdict is not None]


def _critic(path: Path) -> CriticReport:
    return PoetryCritic().critique(path)


def _not_checked(report: CriticReport) -> list[Claim]:
    return [r for r in report.not_checked if r.kind == "platform"]


# ---------------------------------------------------------------- choice A: a README that contradicts itself


def test_a_readme_that_says_both_is_contradicted_and_names_both_lines(tmp_path: Path):
    report = _critic(
        _tree(
            tmp_path,
            "Runs on Linux, macOS and Windows.\n\nWindows is not supported.",
            ci=_matrix("ubuntu-latest", "macos-15", "windows-2025"),
        )
    )
    assert _state(report) == [State.EVIDENCE_CONTRADICTS, State.EVIDENCE_CONTRADICTS]
    assert report.outcome is Outcome.FAIL
    first, second = _rows(report)
    assert first.provenance is not None and second.provenance is not None
    assert first.provenance.claim_at.line == 5 and second.provenance.claim_at.line == 7
    assert any(e.path == "README.md" and e.line == 7 for e in first.provenance.evidence)
    assert any(e.path == "README.md" and e.line == 5 for e in second.provenance.evidence)
    for row in (first, second):
        assert row.provenance is not None
        assert row.provenance.basis == "inferred"
        assert "line 5" in row.provenance.reason and "line 7" in row.provenance.reason
        assert "cannot tell which" in row.provenance.reason


def test_a_clash_is_contradicted_even_with_no_ci_at_all(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Works on Windows and Linux.\n\nIt is not supported on Windows, and Windows is not supported."))
    assert State.EVIDENCE_CONTRADICTS in _state(report)
    assert report.outcome is Outcome.FAIL


def test_ci_on_windows_and_one_command_not_on_windows_do_not_clash(tmp_path: Path):
    report = _critic(
        _tree(
            tmp_path,
            "CI runs on Linux, Windows and macOS.\n\nThe finish command does not run on Windows.",
            ci=_matrix("ubuntu-latest", "windows-2025", "macos-15"),
        )
    )
    assert _state(report) == [State.EVIDENCE_SUPPORTS]
    assert report.outcome is Outcome.PASS


def test_a_past_denial_does_not_clash_with_a_current_claim(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Windows.\n\nBefore 0.3, Windows was not supported.", ci=_matrix("windows-2025")))
    assert _state(report) == [State.EVIDENCE_SUPPORTS]
    assert report.outcome is Outcome.PASS


def test_a_pronoun_denial_is_not_read_so_it_does_not_clash(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Windows.\n\nIt does not run on Windows.", ci=_matrix("windows-2025")))
    assert State.EVIDENCE_CONTRADICTS not in _state(report)
    assert report.outcome is Outcome.PASS


def test_a_different_system_is_no_clash(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Linux.\n\nWindows is not supported.", ci=_matrix("ubuntu-latest")))
    assert _state(report) == [State.EVIDENCE_SUPPORTS]
    assert report.outcome is Outcome.PASS


# ---------------------------------------------------------------- support only, never false from absence


def test_a_platform_ci_does_not_run_is_insufficient_never_false(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Windows.", ci=_matrix("ubuntu-latest")))
    assert _state(report) == [State.EVIDENCE_INSUFFICIENT]
    assert report.outcome is Outcome.INCOMPLETE
    (row,) = _rows(report)
    assert row.provenance is not None and "Windows" in row.provenance.reason and "not evidence" in row.provenance.reason


def test_no_evidence_at_all_is_insufficient(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path, "Runs on Linux, macOS and Windows."))) == [State.EVIDENCE_INSUFFICIENT]


def test_the_ci_matrix_supports_through_a_matrix_variable(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Linux, macOS and Windows.", ci=_matrix("ubuntu-latest", "macos-14", "windows-latest")))
    assert _state(report) == [State.EVIDENCE_SUPPORTS]
    (row,) = _rows(report)
    assert row.provenance is not None
    assert row.provenance.basis == "inferred"
    assert any(e.path == ".github/workflows/ci.yml" for e in row.provenance.evidence)
    assert "not that a job passed" in row.provenance.reason


def test_a_plain_runs_on_label_supports(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path, "Works on macOS.", ci=_job("macos-15")))) == [State.EVIDENCE_SUPPORTS]


def test_the_classifiers_support(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path / "a", "Runs on Windows.", classifiers=("Microsoft :: Windows",)))) == [State.EVIDENCE_SUPPORTS]
    assert _state(_critic(_tree(tmp_path / "b", "Runs on macOS and Linux.", classifiers=("MacOS", "POSIX :: Linux")))) == [
        State.EVIDENCE_SUPPORTS
    ]
    assert _state(_critic(_tree(tmp_path / "c", "Runs on Linux, macOS and Windows.", classifiers=("OS Independent",)))) == [
        State.EVIDENCE_SUPPORTS
    ]


def test_a_job_that_does_not_run_the_project_backs_nothing(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Linux.", ci=_job("ubuntu-24.04", steps="      - run: cargo test --locked\n")))
    assert _state(report) == [State.EVIDENCE_INSUFFICIENT]


def test_a_self_hosted_or_unknown_runner_backs_nothing_and_is_named(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Linux.", ci=_job("[self-hosted, linux]")))
    assert _state(report) == [State.EVIDENCE_INSUFFICIENT]
    (row,) = _rows(report)
    assert row.provenance is not None and "self-hosted" in row.provenance.reason


def test_a_job_with_a_condition_backs_nothing(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Windows.", ci=_job("windows-2025", extra="    if: github.event_name == 'push'\n")))
    assert _state(report) == [State.EVIDENCE_INSUFFICIENT]


def test_matrix_exclude_and_include(tmp_path: Path):
    excluded = (
        "jobs:\n  test:\n    runs-on: ${{ matrix.os }}\n    strategy:\n      matrix:\n"
        "        os: [ubuntu-latest, windows-latest]\n        exclude:\n          - os: windows-latest\n"
        "    steps:\n" + _RUNS_THE_PROJECT
    )
    assert _state(_critic(_tree(tmp_path / "a", "Runs on Windows.", ci=excluded))) == [State.EVIDENCE_INSUFFICIENT]
    included = (
        "jobs:\n  test:\n    runs-on: ${{ matrix.os }}\n    strategy:\n      matrix:\n"
        "        os: [ubuntu-latest]\n        include:\n          - os: macos-15\n"
        "    steps:\n" + _RUNS_THE_PROJECT
    )
    assert _state(_critic(_tree(tmp_path / "b", "Runs on macOS.", ci=included))) == [State.EVIDENCE_SUPPORTS]


def test_a_block_list_matrix_is_read(tmp_path: Path):
    ci = (
        "jobs:\n  test:\n    runs-on: ${{ matrix.os }}\n    strategy:\n      matrix:\n        os:\n"
        "          - ubuntu-latest\n          - 'windows-2025'\n    steps:\n" + _RUNS_THE_PROJECT
    )
    assert _state(_critic(_tree(tmp_path, "Runs on Linux and Windows.", ci=ci))) == [State.EVIDENCE_SUPPORTS]


# ---------------------------------------------------------------- tested claims and denials


def test_a_tested_claim_is_backed_by_ci_only(tmp_path: Path):
    assert _state(_critic(_tree(tmp_path / "a", "Tested on Windows.", ci=_matrix("windows-2025")))) == [State.EVIDENCE_SUPPORTS]
    assert _state(_critic(_tree(tmp_path / "b", "Tested on Windows.", classifiers=("Microsoft :: Windows",)))) == [
        State.EVIDENCE_INSUFFICIENT
    ]


def test_a_denial_alone_is_never_false_changes_no_outcome_and_leaves_the_census(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Windows is not supported.", ci=_matrix("windows-2025")))
    assert _rows(report) == []
    (row,) = _not_checked(report)
    assert row.verdict is not None and row.verdict.state is State.NOT_CHECKED
    assert report.outcome is Outcome.PASS
    assert not [m for m in report.unread if "platform" in m.kinds]


def test_a_split_sentence_reads_both_halves(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Demo runs on Linux and macOS, not on Windows.", ci=_matrix("ubuntu-latest", "macos-15")))
    assert _state(report) == [State.EVIDENCE_SUPPORTS]
    assert [r.verdict.state for r in _not_checked(report) if r.verdict is not None] == [State.NOT_CHECKED]
    assert report.outcome is Outcome.PASS


# ---------------------------------------------------------------- sentences that are not read

NOT_CLAIMS = (
    "It runs on Windows.",  # a pronoun: what it points at is not resolved
    "Warden runs on Linux and macOS.",  # another subject
    "The finish command does not run on Windows.",  # one part
    "Before 0.3 it ran on Windows.",  # history
    "Windows was supported until 0.2.",  # history
    "In 2025 Windows is supported.",  # a dated statement
    "Demo should run on Windows.",  # a wish
    "Does demo run on Windows?",  # a question
    "If you are on Windows, demo runs under WSL.",  # a condition
    'The old README said "runs on Windows".',  # reported speech and a quotation
    "Runs on Linux, macOS and Windows, except finish.",  # a scoped claim
    "Not tested on Windows.",  # a record of what was not done
    "Runs on FreeBSD.",  # a system this reader has no evidence for
)


def test_none_of_these_is_read_as_a_platform_claim(tmp_path: Path):
    for n, sentence in enumerate(NOT_CLAIMS):
        report = _critic(_tree(tmp_path / str(n), sentence, ci=_matrix("ubuntu-latest")))
        assert _rows(report) == [] and _not_checked(report) == [], sentence
        assert report.outcome is Outcome.PASS, sentence


def test_headings_tables_and_blockquotes_are_not_read(tmp_path: Path):
    readme = "## Runs on Windows\n\n| System | Runs |\n|---|---|\n| Windows | runs on Windows |\n\n> Runs on Windows."
    report = _critic(_tree(tmp_path, readme, ci=_matrix("ubuntu-latest")))
    assert _rows(report) == [] and _not_checked(report) == []


# ---------------------------------------------------------------- the census and Burnish's own README


def test_a_read_sentence_leaves_the_census_and_an_unread_one_stays(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Linux.\n\nWarden runs on Windows.", ci=_matrix("ubuntu-latest")))
    lines = {m.line for m in report.unread if "platform" in m.kinds}
    assert 5 not in lines and 7 in lines


def test_burnish_own_readme_passes_and_no_platform_sentence_is_called_false():
    report = _critic(ROOT)
    assert report.outcome is Outcome.PASS
    rows = _rows(report)
    assert rows and all(r.verdict is not None and r.verdict.state is State.EVIDENCE_SUPPORTS for r in rows)
    line_44 = [r for r in rows if r.provenance is not None and r.provenance.claim_at.line == 44]
    assert line_44, "the CI sentence on line 44 is read"
    assert not [m for m in report.unread if m.line == 44]
    finish = [m for m in report.unread if "platform" in m.kinds and m.line in (46, 377)]
    assert finish, "the finish sentences stay listed, unread, never called false"


# ---------------------------------------------------------------- red-team of this change


def test_a_runner_image_name_is_not_a_system_name(tmp_path: Path):
    # "windows-2025" names a runner image; read as Windows, this sentence was "tested on macOS and Windows", dropping Linux
    report = _critic(
        _tree(
            tmp_path,
            "CI runs the Python job on ubuntu-latest, windows-2025 and macos-15.",
            ci=_matrix("ubuntu-latest", "windows-2025", "macos-15"),
        )
    )
    assert _rows(report) == []


def test_only_the_sentence_read_leaves_the_census_not_its_whole_line(tmp_path: Path):
    # Burnish's README writes a bullet as one long line: reading one sentence took every sentence of the line off
    report = _critic(_tree(tmp_path, "Runs on Linux. Warden runs on Windows.", ci=_matrix("ubuntu-latest")))
    assert _state(report) == [State.EVIDENCE_SUPPORTS]
    assert [m.words for m in report.unread if "platform" in m.kinds] == ["Warden runs on Windows."]


def test_the_same_holds_for_a_python_version_sentence(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Works on Python 3.11 or newer. Not run: CI on GitHub, Python 3.11 and 3.12, the Rust jobs."))
    assert [m.line for m in report.unread if "python-version" in m.kinds] == [5]


def test_the_tests_as_subject_make_a_tested_claim(tmp_path: Path):
    # "tests" was taken for the verb, so "Tests run on Linux" read as a claim that the program runs on Linux
    report = _critic(_tree(tmp_path, "Tests run on Windows.", classifiers=("Microsoft :: Windows",)))
    assert _state(report) == [State.EVIDENCE_INSUFFICIENT]  # a tested claim: the classifier cannot back it


def test_windows_subsystem_for_linux_is_another_system(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Windows Subsystem for Linux.", ci=_matrix("ubuntu-latest")))
    assert _rows(report) == [] and _not_checked(report) == []


def test_a_denial_scoped_to_one_part_does_not_clash(tmp_path: Path):
    # "for the finish command" comes after the verb; read as about the whole program, it made a false FAIL
    report = _critic(
        _tree(
            tmp_path,
            "Runs on Linux and Windows.\n\nWindows is not supported for the finish command.",
            ci=_matrix("ubuntu-latest", "windows-2025"),
        )
    )
    assert _state(report) == [State.EVIDENCE_SUPPORTS]
    assert report.outcome is Outcome.PASS


def test_ci_named_after_the_verb_makes_a_tested_claim(tmp_path: Path):
    report = _critic(_tree(tmp_path, "Runs on Windows in CI.", classifiers=("Microsoft :: Windows",)))
    assert _state(report) == [State.EVIDENCE_INSUFFICIENT]  # tested: the classifier cannot back it
