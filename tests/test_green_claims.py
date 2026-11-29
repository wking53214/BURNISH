"""Claims that every test passes (0.5.23, Campaign 2 part 6b).

"All tests pass" was read and marked not settled, but the outcome stayed PASS where an unbacked count ends INCOMPLETE, and
"Every test passes", "The tests are green" and "No tests fail" were not read at all. An unmeasured claim that the whole suite
passes now ends INCOMPLETE like an unbacked count, the other phrasings are read the same way, and a measured suite still
settles them: a clean run agrees, a failing run is a contradiction.
"""

from pathlib import Path

import pytest

from burnish import cli
from burnish.critic import Outcome, PoetryCritic
from cns.suite import SuiteRun

from burnish.verify import claims as claim_reader
from burnish.verify.claims import judge
from burnish.verify.drift import check_test_claims
from burnish.verify.verdict import State

PYPROJECT = '[project]\nname = "demo"\nversion = "0.1.0"\ndependencies = []\n'

GREEN_SENTENCES = [
    "All tests pass.",
    "All the tests pass.",
    "Every test passes.",
    "Every test is passing.",
    "The tests are green.",
    "The tests pass.",
    "The test suite is green.",
    "The test suite passes.",
    "No tests fail.",
    "No test fails.",
    "No tests are failing.",
]

NOT_A_CLAIM = [
    "If the tests are green, Warden accepts the change.",
    "When all tests pass, the finisher stops.",
    "Not all tests pass yet.",
    "We want every test to pass.",
    "No tests are skipped.",
    "Every test file has a docstring.",
    "The tests are written with pytest.",
    "It is not true that the tests are green.",
    'The README once said "all tests pass".',
    "The finisher reports whether all tests pass in the section it writes.",
    "Previously the tests were green.",
    "Warden accepts a change once all tests pass.",
    "The finisher never runs unless the tests are green.",
    "Burnish checks that the tests pass.",
    "Make sure the tests pass before you merge.",
    "Check the tests pass.",
    "Every test passes through the fixture first.",
    "No tests fail to collect.",
    "The tests passed in 0.5.20.",
    "Run pytest; the tests should pass.",
]


def _root(root: Path, readme: str) -> Path:
    (root / "demo").mkdir()
    (root / "demo" / "__init__.py").write_text('"""demo."""\n', encoding="utf-8")
    (root / "README.md").write_text(f"# demo\n\n{readme}\n", encoding="utf-8")
    (root / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    return root


def _kinds(sentence: str) -> list[str]:
    return [c.kind for c in claim_reader.test_claims(f"# demo\n\n{sentence}\n")]


# ---- every phrasing of the claim is read, and only those

@pytest.mark.parametrize("sentence", GREEN_SENTENCES)
def test_each_phrasing_of_the_green_claim_is_read(sentence: str):
    assert _kinds(sentence) == ["green"]


@pytest.mark.parametrize("sentence", NOT_A_CLAIM)
def test_a_condition_a_wish_a_denial_or_another_subject_is_not_read(sentence: str):
    assert _kinds(sentence) == []


def test_one_sentence_that_says_it_two_ways_is_one_claim():
    assert _kinds("All the tests pass, so the tests are green.") == ["green"]


# ---- unmeasured: INCOMPLETE, never PASS and never FAIL

@pytest.mark.parametrize("sentence", GREEN_SENTENCES)
@pytest.mark.parametrize("collected", [None, 0, 12])
def test_an_unmeasured_green_claim_ends_incomplete(tmp_path: Path, sentence: str, collected: int | None):
    report = PoetryCritic().critique(_root(tmp_path, sentence), collected=collected)
    assert report.outcome is Outcome.INCOMPLETE
    rows = [c for c in report.claims if c.kind == "tests"]
    assert len(rows) == 1
    assert rows[0].verdict is not None and rows[0].verdict.state is State.EVIDENCE_INSUFFICIENT


@pytest.mark.parametrize("sentence", GREEN_SENTENCES)
def test_the_drift_for_an_unmeasured_green_claim_is_unverifiable_with_or_without_a_count(sentence: str):
    for collected in (None, 12):
        drifts = check_test_claims(f"# demo\n\n{sentence}\n", collected)
        assert [d.verdict for d in drifts] == ["unverifiable"]
        assert drifts[0].provenance is not None and drifts[0].provenance.basis in {"none", "direct"}


def test_the_drift_names_the_missing_measurement_not_a_count():
    without = check_test_claims("# demo\n\nAll tests pass.\n", None)[0].problem
    with_count = check_test_claims("# demo\n\nAll tests pass.\n", 12)[0].problem
    assert "no measurement" in without and "count of" not in without
    assert "not whether they pass" in with_count and "12" not in with_count


def test_the_command_exits_four_for_an_unmeasured_green_claim(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    assert cli.main(["critic", str(_root(tmp_path, "The tests are green."))]) == cli.EXIT_INCOMPLETE
    capsys.readouterr()


def test_a_readme_with_no_such_claim_still_passes(tmp_path: Path):
    assert PoetryCritic().critique(_root(tmp_path, "It does one small thing.")).outcome is Outcome.PASS


def test_an_unbacked_count_and_an_unmeasured_green_claim_still_end_the_same_way(tmp_path: Path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    count = PoetryCritic().critique(_root(tmp_path / "a", "There are 12 tests."))
    green = PoetryCritic().critique(_root(tmp_path / "b", "All tests pass."))
    assert count.outcome is green.outcome is Outcome.INCOMPLETE


# ---- measured: the suite settles it, as before

@pytest.mark.parametrize("sentence", GREEN_SENTENCES)
def test_a_clean_measured_suite_agrees_and_a_failing_one_contradicts(sentence: str):
    claim = claim_reader.test_claims(f"# demo\n\n{sentence}\n")[0]
    assert judge(claim, SuiteRun(ran=True, passed=5))[0]
    assert not judge(claim, SuiteRun(ran=True, passed=5, failed=1))[0]
    assert not judge(claim, SuiteRun(ran=True, passed=5, errors=1))[0]
    agrees, said = judge(claim, None)
    assert not agrees and "unmeasured" in said


# ---- the README of this repository no longer lists the limit as open

def test_the_readme_no_longer_lists_this_as_a_limit():
    readme = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
    assert "an unmeasured \"all tests pass\" ends PASS" not in readme
    assert "are not read at all" not in readme
