"""Campaign 2, part 5: dependency VERSION claims ("Pinned to requests==2.31.0", "Requires requests 2.31 or newer").

A sentence naming a package with no version ("Requires numpy") is the existing `requires` kind, judged by
`burnish.verify.evidence`; this release does not change it, and the census now lists it when no check read it.


The owner's ruling these tests hold (Nov 28, choice A, support only):

  * A sentence naming a dependency is backed by what pyproject.toml declares or what the code imports. It is never called
    false because nothing shows the dependency: a package can come from the system or from an install step.
  * It is contradicted only by direct evidence: a declared version range that excludes the version the README names, or a
    declared exact pin that is another version.
  * A name that pyproject.toml does not declare and the code does not import is not judged. The sentence stays on the
    census, so it is listed and nothing is hidden.
  * A declaration only in an optional extra, behind an environment marker, or a range where the README says "pinned", is
    EVIDENCE_INSUFFICIENT, never SUPPORTS.

Written failing first, before `burnish.verify.dependencies` existed.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from burnish.critic import Claim, CriticReport, Outcome, PoetryCritic
from burnish.verify.verdict import State


def _tree(tmp_path: Path, readme: str, deps: str = "[]", extra: str = "", code: str = "") -> Path:
    tmp_path.mkdir(parents=True, exist_ok=True)
    lines = ["[project]", 'name = "demo"', 'version = "1"', f"dependencies = {deps}", 'requires-python = ">=3.11"']
    if extra:
        lines += ["[project.optional-dependencies]", extra]
    lines += ["[project.scripts]", 'demo = "demo.cli:run"']
    (tmp_path / "pyproject.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "__init__.py").write_text('"""Demo."""\n', encoding="utf-8")
    (tmp_path / "demo" / "cli.py").write_text('"""Cli."""\n' + code + "\n\ndef run():\n    return 0\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("# demo\n\nA small tool.\n\n" + readme + "\n", encoding="utf-8")
    return tmp_path


def _rows(report: CriticReport) -> list[Claim]:
    return [r for r in report.claims if r.kind == "dependency"]


def _state(tmp_path: Path, readme: str, **tree: str) -> tuple[State | None, CriticReport]:
    report = PoetryCritic().critique(_tree(tmp_path, readme, **tree))
    rows = _rows(report)
    assert len(rows) <= 1, [r.text for r in rows]
    verdict = rows[0].verdict if rows else None
    return (verdict.state if verdict is not None else None), report


S, C, U = State.EVIDENCE_SUPPORTS, State.EVIDENCE_CONTRADICTS, State.EVIDENCE_INSUFFICIENT


@pytest.mark.parametrize(
    "readme, deps, extra, code, want",
    [
        # exact pins
        ("Pinned to requests==2.31.0.", '["requests==2.31.0"]', "", "", S),
        ("Pinned to requests==2.31.0.", '["requests==2.30.0"]', "", "", C),
        ("Pinned to requests==2.31.0.", '["requests>=2.0"]', "", "", U),  # a range is not a pin; a lock file may pin it
        ("Pinned to requests==9.9.9.", '["requests<2"]', "", "", C),  # pip would refuse that version
        ("Pinned to requests 2.31.0.", '["requests==2.31.0"]', "", "", S),
        ("Pinned to requests 2.31.0.", '["requests==2.30.0"]', "", "", C),
        ("requests is pinned to 2.31.0.", '["requests==2.31.0"]', "", "", S),
        # minimums
        ("Requires requests 2.31 or newer.", '["requests>=2.31"]', "", "", S),
        ("Requires requests 2.31 or newer.", '["requests>=2.0"]', "", "", U),
        ("Requires requests 2.31 or newer.", '["requests<2"]', "", "", C),  # no allowed version is that new
        ("Requires requests>=2.31.", '["requests>=2.31"]', "", "", S),
        ("Needs requests 2.31.", '["requests>=2.31"]', "", "", S),
        ("Needs requests 2.31.", '["requests>=2.0"]', "", "", U),
        ("Needs requests 9.9.", '["requests<2"]', "", "", C),
        ("Depends on requests 2.31 or later.", '["requests>=2.31,<3"]', "", "", S),
        # declared only as an optional extra, imported only, or marked: not settled
        ("Requires numpy 1.26 or newer.", "[]", 'plots = ["numpy>=1.26"]', "", U),
        ("Requires numpy 1.26 or newer.", "[]", "", "import numpy\n", U),  # imported, but no version declared
        ("Pinned to requests==9.9.9.", '["requests<2; python_version < \'3.12\'"]', "", "", U),
        # a name written in another style is the same distribution
        ("Pinned to Typing_Extensions==4.9.0.", '["typing-extensions==4.9.0"]', "", "", S),
        # a name nothing shows is not judged, only listed
        ("Pinned to numpy==1.26.0.", '["requests"]', "", "", None),
        ("Requires git 2.30 or newer.", '["requests"]', "", "", None),
        # a sentence with no version is the existing kind, not this one
        ("Requires requests.", '["requests>=2.0"]', "", "", None),
    ],
)
def test_the_verdict_for_a_dependency_claim(tmp_path: Path, readme: str, deps: str, extra: str, code: str, want) -> None:
    state, _ = _state(tmp_path, readme, deps=deps, extra=extra, code=code)
    assert state == want


def test_two_names_in_one_sentence_are_two_claims(tmp_path: Path) -> None:
    report = PoetryCritic().critique(
        _tree(tmp_path, "Requires requests 2.31 or newer and tomli 2.0 or newer.", deps='["requests>=2.31", "tomli>=2.0"]'))
    assert sorted(r.verdict.state.value for r in _rows(report) if r.verdict is not None) == [S.value, S.value]


@pytest.mark.parametrize(
    "sentence",
    [
        "Before 0.3 it required requests 2.0.",  # history
        "It used to depend on requests 2.0.",
        "In 2025 the tool needed requests 2.0.",  # a date
        "This tool does not require requests 9.9.",  # a denial
        "It never needs requests 9.9.",
        "It will require requests 9.9 someday.",  # a wish
        "You should require requests 9.9.",
        "If you want plots, it requires requests 9.9.",  # a condition
        "The finish command requires requests 9.9.",  # another subject
        "It requires requests 9.9.",  # only a pronoun
        "The docs claim it requires requests 9.9.",  # reported speech
        'The badge says "requires requests 9.9".',  # a quotation
        "Does it require requests 9.9?",  # a question
        "Requires requests 9.9 for plots only.",  # scoped
        "Requires everything except requests 9.9.",
        "Requires Python 3.11 or newer.",  # not a dependency name
        "Requires a C compiler.",  # an article is not a name
        "Requires requests 9.9 or httpx 9.9.",  # alternatives: neither is required
    ],
)
def test_sentences_that_are_not_claims_make_no_row(tmp_path: Path, sentence: str) -> None:
    state, _ = _state(tmp_path, sentence, deps='["requests<2", "httpx<2"]')
    assert state is None


def test_a_heading_a_table_and_a_blockquote_make_no_row(tmp_path: Path) -> None:
    readme = "## Requires requests 9.9\n\n| Needs | requests 9.9 |\n| --- | --- |\n\n> Requires requests 9.9.\n"
    assert _rows(PoetryCritic().critique(_tree(tmp_path, readme, deps='["requests<2"]'))) == []


def test_the_outcome_follows_the_verdict(tmp_path: Path) -> None:
    ok = PoetryCritic().critique(_tree(tmp_path / "a", "Requires requests 2.31 or newer.", deps='["requests>=2.31"]'))
    unsure = PoetryCritic().critique(_tree(tmp_path / "b", "Requires numpy 1.26 or newer.", extra='plots = ["numpy>=1.26"]'))
    wrong = PoetryCritic().critique(_tree(tmp_path / "c", "Pinned to requests==9.9.9.", deps='["requests<2"]'))
    assert ok.outcome is Outcome.PASS
    assert unsure.outcome is Outcome.INCOMPLETE
    assert wrong.outcome is Outcome.FAIL


def test_a_contradiction_names_the_declaration_and_the_readme_line(tmp_path: Path) -> None:
    _, report = _state(tmp_path, "Pinned to requests==9.9.9.", deps='["requests<2"]')
    row = _rows(report)[0]
    assert row.provenance is not None
    assert row.provenance.claim_at.path == "README.md" and row.provenance.claim_at.line == 5
    assert any(e.path == "pyproject.toml" and e.line > 0 for e in row.provenance.evidence)
    assert row.provenance.basis == "direct"
    assert "requests" in row.provenance.reason and "9.9.9" in row.provenance.reason


def test_what_was_not_read_is_said(tmp_path: Path) -> None:
    _, report = _state(tmp_path, "Requires requests 2.31 or newer.", deps='["requests>=2.31"]')
    provenance = _rows(report)[0].provenance
    assert provenance is not None
    said = " ".join(provenance.not_inspected).lower()
    for word in ("requirements", "lock", "system"):
        assert word in said


def test_a_name_nothing_shows_is_listed_on_the_census_not_judged(tmp_path: Path) -> None:
    report = PoetryCritic().critique(_tree(tmp_path, "Requires numpy 1.26 or newer."))
    assert _rows(report) == []
    assert report.outcome is Outcome.PASS
    assert any("dependency" in m.kinds for m in report.unread)


def test_a_sentence_read_leaves_the_census(tmp_path: Path) -> None:
    report = PoetryCritic().critique(_tree(tmp_path, "Requires requests 2.31 or newer.", deps='["requests>=2.31"]'))
    assert not any("dependency" in m.kinds for m in report.unread)


def test_only_the_sentence_read_leaves_the_census(tmp_path: Path) -> None:
    readme = "Requires requests 2.31 or newer. It also needs numpy 1.26 or newer."
    report = PoetryCritic().critique(_tree(tmp_path, readme, deps='["requests>=2.31"]'))
    listed = [m.words for m in report.unread if "dependency" in m.kinds]
    assert listed == ["It also needs numpy 1.26 or newer."]


def test_a_git_pin_sentence_is_not_listed_as_a_dependency_version_claim(tmp_path: Path) -> None:
    """The git-pin check owns "pinned by its release tag (@v4.4.0)": the census must not list it a second time."""
    readme = "It is pinned by its release tag (@v4.4.0) and the commit 3c33217."
    report = PoetryCritic().critique(_tree(tmp_path, readme))
    assert not any("dependency" in m.kinds for m in report.unread)


def test_a_pypi_pin_is_no_longer_called_a_missing_git_pin(tmp_path: Path) -> None:
    """Found by pressure-testing 0.5.20: "Pinned to requests 2.31.0" ended FAIL, "pyproject.toml pins no git dependency"."""
    report = PoetryCritic().critique(_tree(tmp_path, "Pinned to requests 2.31.0.", deps='["requests==2.31.0"]'))
    assert report.outcome is Outcome.PASS
    assert [c.kind for c in report.claims if c.kind == "pin"] == []


def test_a_git_pin_is_still_checked(tmp_path: Path) -> None:
    deps = '["cns @ git+https://github.com/x/cns@v4.4.0"]'
    report = PoetryCritic().critique(_tree(tmp_path, "Pinned to cns v9.9.9.", deps=deps))
    assert report.outcome is Outcome.FAIL
    assert [c.kind for c in report.claims if c.kind == "pin"]


def test_a_tree_without_pyproject_judges_no_dependency_name(tmp_path: Path) -> None:
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "README.md").write_text("# demo\n\nA small tool.\n\nRequires requests 2.31 or newer.\n", encoding="utf-8")
    assert _rows(PoetryCritic().critique(tmp_path)) == []


def test_a_quoted_pin_example_is_not_a_claim(tmp_path: Path) -> None:
    """Found while writing 0.5.21: a README that quotes the example "Pinned to v9.9.9" failed on its own quotation."""
    deps = '["cns @ git+https://github.com/x/cns@v4.4.0"]'
    report = PoetryCritic().critique(_tree(tmp_path, 'The pin check reads a sentence such as "Pinned to cns v9.9.9."', deps=deps))
    assert report.outcome.name == "PASS"
    assert not [c for c in report.claims if c.kind == "pin"]
