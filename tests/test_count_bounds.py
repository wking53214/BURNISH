"""Ceiling and approximate test counts (0.5.22, Campaign 2 part 6).

"Under 5 tests" and "about 20 tests" were read as exact counts, so a true README failed with a FAIL that was not a
contradiction. A ceiling ("under", "fewer than", "less than", "below", "at most", "up to") now holds the suite to the
limit, with the edge written exactly; an approximate count ("about", "roughly", "around", "nearly", "almost") has no
edge to test and is never judged. A ceiling word is read only in a sentence about the whole suite's size.
"""

from pathlib import Path

import pytest

from burnish.critic import Outcome, PoetryCritic
from cns.suite import SuiteRun

from burnish.verify import claims as claim_reader
from burnish.verify.claims import judge, unchecked_mentions
from burnish.verify.drift import check_test_claims

PYPROJECT = '[project]\nname = "demo"\nversion = "0.1.0"\ndependencies = []\n'


def _verdicts(readme: str, collected: int | None) -> list[str]:
    return [d.verdict for d in check_test_claims(readme, collected)]


def _outcome(root: Path, readme: str, collected: int | None) -> Outcome:
    (root / "demo").mkdir()
    (root / "demo" / "__init__.py").write_text('"""demo."""\n', encoding="utf-8")
    (root / "README.md").write_text(f"# demo\n\n{readme}\n", encoding="utf-8")
    (root / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    return PoetryCritic().critique(root, collected=collected).outcome


# ---- a ceiling is judged against the collected count, with the edge exact

@pytest.mark.parametrize("sentence, collected, expected", [
    ("The suite has under 5 tests.", 2, []),
    ("The suite has under 5 tests.", 4, []),
    ("The suite has under 5 tests.", 5, ["disagrees"]),
    ("The suite has under 5 tests.", 20, ["disagrees"]),
    ("Fewer than 100 tests exist.", 20, []),
    ("Fewer than 100 tests exist.", 100, ["disagrees"]),
    ("Less than 5 tests exist.", 4, []),
    ("Less than 5 tests exist.", 5, ["disagrees"]),
    ("Below 5 tests are collected.", 4, []),
    ("At most 5 tests exist.", 5, []),
    ("At most 5 tests exist.", 6, ["disagrees"]),
    ("Up to 5 tests are collected.", 5, []),
    ("Up to 5 tests are collected.", 6, ["disagrees"]),
])
def test_a_ceiling_is_broken_only_by_a_collected_count_above_it(sentence: str, collected: int, expected: list[str]):
    assert _verdicts(sentence, collected) == expected


def test_a_ceiling_with_nothing_collected_is_unverifiable_like_any_count():
    assert _verdicts("The suite has under 5 tests.", None) == ["unverifiable"]


def test_a_broken_ceiling_says_a_ceiling_not_a_count_of_the_limit():
    (drift,) = check_test_claims("The suite has under 5 tests.", 20)
    assert "ceiling" in drift.problem and "count of 5" not in drift.problem


# ---- the outcome follows: a true ceiling is not a FAIL

def test_a_true_ceiling_does_not_fail_the_readme(tmp_path: Path):
    assert _outcome(tmp_path, "The suite has under 5 tests.", 2) is Outcome.PASS


def test_a_false_ceiling_fails_the_readme(tmp_path: Path):
    assert _outcome(tmp_path, "The suite has under 5 tests.", 20) is Outcome.FAIL


def test_a_ceiling_with_nothing_collected_ends_incomplete(tmp_path: Path):
    assert _outcome(tmp_path, "The suite has under 5 tests.", None) is Outcome.INCOMPLETE


# ---- an approximate count has no edge: never judged, counted as mentioned and not checked

@pytest.mark.parametrize("sentence", [
    "About 20 tests exist.", "Roughly 20 tests exist.", "Around 20 tests exist.", "Nearly 20 tests exist.",
    "Almost 20 tests exist.", "Approximately 20 tests exist.", "Approx. 20 tests exist.", "Circa 20 tests exist.",
    "~20 tests exist.",
])
@pytest.mark.parametrize("collected", [None, 2, 19, 20, 21])
def test_an_approximate_count_is_never_judged(sentence: str, collected: int | None):
    assert _verdicts(sentence, collected) == []
    assert claim_reader.test_claims(sentence) == []
    assert unchecked_mentions(sentence) == 1


def test_an_approximate_count_changes_no_outcome(tmp_path: Path):
    assert _outcome(tmp_path, "About 20 tests exist.", 2) is Outcome.PASS


# ---- a ceiling about something other than the suite's size is not judged against it

@pytest.mark.parametrize("sentence", [
    "Up to 5 tests run in parallel.",
    "At most 5 tests live in each file.",
    "Under 5 tests pass on a slow machine.",
    "Fewer than 5 tests cover and compare the parser.",
])
def test_a_ceiling_about_another_subject_is_left_alone(sentence: str):
    assert _verdicts(sentence, 20) == []
    assert claim_reader.test_claims(sentence) == []


def test_up_to_five_tests_in_parallel_no_longer_fails(tmp_path: Path):
    assert _outcome(tmp_path, "Up to 5 tests run in parallel.", 20) is Outcome.PASS


@pytest.mark.parametrize("sentence", ["No more than 5 tests exist.", "Not more than 5 tests exist."])
def test_no_more_than_is_read_as_a_denial_and_left_alone(sentence: str):
    assert _verdicts(sentence, 20) == []
    assert claim_reader.test_claims(sentence) == []


# ---- the old readings are kept

@pytest.mark.parametrize("sentence, collected, expected", [
    ("The suite has 12 tests.", 12, []),
    ("The suite has 12 tests.", 20, ["disagrees"]),
    ("At least 3 tests exist.", 2, ["disagrees"]),
    ("At least 3 tests exist.", 20, []),
    ("Over 5 tests exist.", 20, []),
])
def test_exact_and_floor_counts_are_judged_as_before(sentence: str, collected: int, expected: list[str]):
    assert _verdicts(sentence, collected) == expected


def test_a_ceiling_and_an_exact_count_of_the_same_number_are_both_read():
    claims = claim_reader.test_claims("The suite has 5 tests. Also, at most 5 tests are collected.")
    assert sorted(c.bound for c in claims) == ["", "le"]


# ---- against a measured suite (the Warden path)

@pytest.mark.parametrize("sentence, passed, agrees", [
    ("The suite has under 5 tests.", 4, True),
    ("The suite has under 5 tests.", 5, False),
    ("At most 5 tests exist.", 5, True),
    ("At most 5 tests exist.", 6, False),
])
def test_a_ceiling_is_judged_against_the_measured_suite(sentence: str, passed: int, agrees: bool):
    (claim,) = claim_reader.test_claims(sentence)
    result, said = judge(claim, SuiteRun(ran=True, passed=passed))
    assert result is agrees
    assert ("ceiling" in said) and ("count of 5" not in said)
