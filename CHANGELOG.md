# Changelog

All notable changes to Burnish are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project follows
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). Releases of this version are not tagged yet: tagging is the
owner's decision and has not been made. Tags named `v0.10.0`, `v0.3.20` and `v0.3.27` do exist, left over from the earlier Streamline numbering
before the rename; none of them corresponds to a version recorded here. The links at the foot of
this file therefore point at commits (compare views between them), not at tags. Each version's link ends at the last commit
before the commit that sets that version, which cannot name itself. The `[Unreleased]` link is a compare view that starts at
the commit that set the latest version and ends at the head commit the link names; a commit cannot name itself, so it lags
the true head by the commit that last wrote it.

## [Unreleased]

## [0.5.32] - 2026-12-30, not tagged

### Changed

- The CNS pin moves from `v4.5.1` to `v5.0.0` (`728eda653956865dd3032104d355780191fae8de`, a lightweight tag; the breaking changes are in `cns_composition`, and the `cns` package is the same in both but for its version string) and the Warden pin from `1a2bd3bc3646b987da368d8a4f03d2fc0716d1e5` to `b5f2b99f9e6cdc471cb4582964f5ea1dc63bbabf`, the Warden commit that moves its own CNS pin to `v5.0.0` (Warden 1.4.1, after its tag `v1.4.1`; Warden's code is that of 1.3.0 but for the version string). The two move together because pip refuses two different `cns` pins in one install. Changed in `pyproject.toml` and the tests that state the pin; no Burnish code changed.
- The Warden pin moves from `b5f2b99f9e6cdc471cb4582964f5ea1dc63bbabf` to `e777d6504f966604eea4fc1077a526567736250b` (still Warden 1.4.1), the Warden commit that moves its own ghost_tools pin from `f2ec2f1` (1.11.0) to `6df7689` (1.12.0). Warden's code and its CNS pin (`v5.0.0`) are the same; what Ghost reports inside a Warden run changes (the numbers are in Warden's changelog).

## [0.5.31] - 2026-12-23, not tagged

### Changed

- The Warden pin moves from `2911c4719c6559ef341c0613d1abdbcda4d88494` to `1a2bd3bc3646b987da368d8a4f03d2fc0716d1e5`, the commit Warden's tag `v1.3.0` is on (Warden 1.3.0, CNS `v4.5.1` at both). 1.3.0 can have the Judge's evidence signed through SIGNET and have the Judge check it first; both are off unless asked for. Changed in `pyproject.toml`; no Burnish code changed.
- The `dev` extra pins ruff to `0.17.8`, the version CI already resolved to, so a new ruff release cannot fail CI on unchanged code (merged earlier the same day as pull request #81, recorded here).

## [0.5.30] - 2026-12-23, not tagged

### Changed

- The CNS pin moves from `v4.4.0` to `v4.5.1` (`37e336a9ce82f34c26e4e4d7d9ae9666596b5604`, a lightweight tag; the `cns` package is the same in both but for its version string) and the Warden pin from `cfb7c7270eca2c2a2e74c4c53f272361a416cf26` to `2911c4719c6559ef341c0613d1abdbcda4d88494`, the Warden commit that moves its own CNS pin to `v4.5.1`, three commits after its tag `v1.2.0` (still Warden 1.2.0, no Warden code changed), both in `pyproject.toml` and the tests that state the pin. The two move together because pip refuses two different `cns` pins in one install. No Burnish code changed.

## [0.5.29] - 2026-12-21, not tagged

### Changed

- The Warden pin moves from `2a0de6da1a1c6e1bd4e4f2afbdc6d7ca4e418fcd` to `cfb7c7270eca2c2a2e74c4c53f272361a416cf26` (Warden 1.1.0 to 1.2.0, CNS `v4.4.0` at both; the new one is the commit Warden's tag `v1.2.0` is on, whose signed run record also covers the receipt's approver key fingerprint and final verdict), in `pyproject.toml`, whose pin comment now says Warden 1.2.0. Reason: JUDGE moves to `cfb7c72` and the stack moves to one Warden again. No Burnish code changed.

## [0.5.28] - 2026-12-14, not tagged

### Changed

- The Warden pin moves from `249966e0e30d610f770516cb9dfa4462d9f834ea` to `2a0de6da1a1c6e1bd4e4f2afbdc6d7ca4e418fcd` (Warden 1.0.0 to 1.1.0, CNS `v4.4.0` at both; the new one is the commit Warden's tag `v1.1.0` is on, with the record MAC and the fix for a false REJECT), in `pyproject.toml`, whose pin comment now says Warden 1.1.0. Reason: JUDGE moves to `2a0de6d` and the stack moves to one Warden again. No Burnish code changed.

## [0.5.27] - 2026-12-11, not tagged

### Changed

- The Warden pin moves from `6e1d02b9544c0fa96b41612f7edb9e9a4cc2b576` to `249966e0e30d610f770516cb9dfa4462d9f834ea` (Warden 1.0.0 at both, CNS `v4.4.0` at both; the new one is the merge commit of Warden PR #98, the opt-in `record_mac`), in `pyproject.toml`. Reason: JUDGE and WATCHER_MCU test against `249966e` and the stack moves to one Warden again. No Burnish code changed.

## [0.5.26] - 2026-12-01, not tagged

### Changed

- The CNS pin moves from `v4.3.0` to `v4.4.0` (`3c3321710eba7549bd13ee4c7e227399e4021722`), and the Warden pin from `8c573b267d238a3637154f069488adb23b240496` to `6e1d02b9544c0fa96b41612f7edb9e9a4cc2b576` (Warden 1.0.0 at both; the new one is Warden `main` after its PR #88 and requires CNS `v4.4.0`), in `pyproject.toml`. Reason: CNS 4.4.0 is the current release and every repository that pins CNS moves to it; pip cannot install two CNS URLs. No Burnish code changed.

## [0.5.25] - 2026-11-30, not tagged

### Changed

- The Warden pin moves from `74082ab76fdbe59d996a99225e0031ccb2c4ad25` to `8c573b267d238a3637154f069488adb23b240496` (Warden 1.0.0 at both; `8c573b2` is Warden `main` after its PRs #85 and #86, requires CNS `v4.3.0` and pins ghost_tools `fcff0a0`), in `pyproject.toml`. Reason: the circuit's pins must agree, and JUDGE now pins `8c573b2`. No Burnish code changed.

## [0.5.24] - 2026-11-29, not tagged

### Changed

- The CNS pin moves from `v4.2.0` to `v4.3.0` (`3f033c3d4dbefefdc8e1517696466de8cc7932f5`), and the Warden pin moves from `a0a8e36d8d672fe3f7f5be12445a18dd343e0ac0` to `74082ab76fdbe59d996a99225e0031ccb2c4ad25` (Warden 1.0.0 at both; `74082ab` requires CNS `v4.3.0`), in `pyproject.toml`. Reason: CNS 4.3.0 is the current release, and the old Warden requires CNS `v4.2.0`, so pip could not install the two together. No Burnish code changed.

## [0.5.23] - 2026-11-28, not tagged

### Changed

- An unmeasured claim that the whole suite passes ends INCOMPLETE (exit 4), like an unbacked count, Campaign 2 part 6b. It
  was marked not settled on its row while the outcome stayed PASS. A collected count does not settle it either: it says how
  many tests exist, not whether they pass. A measured suite still agrees with it or contradicts it, as before.
- `readme-critic` lists such a sentence under the claims the tree cannot back and exits 1, as it already did for an
  unbacked count.

### Fixed

- "Every test passes", "The tests are green", "The test suite passes" and "No tests fail" were not read at all. They are now
  read as the same claim as "All tests pass" (`burnish.verify.claims`). A condition ("once all tests pass"), an instruction
  ("make sure the tests pass"), "pass" as motion ("passes through the fixture") and history ("the tests passed in 0.5.20")
  are not claims.

## [0.5.22] - 2026-11-28, not tagged

### Added

- Ceiling counts (`burnish.verify.claims`, `burnish.verify.drift`), Campaign 2 part 6. A sentence about the whole suite's
  size that sets a ceiling ("The suite has under 5 tests", "Fewer than 100 tests exist", "At most 5 tests exist", "Up to
  5 tests are collected") is compared with the collected count and contradicted only when the count is above it: "under",
  "fewer than", "less than" and "below" leave the number out, "at most" and "up to" keep it in. The same ceiling is
  judged against a measured suite when Warden hands one in. With nothing collected it is unverifiable like any count.

### Fixed

- "The suite has under 5 tests" failed a true README with "states a count of 5". Ceiling words were read as exact counts.
- "About 20 tests" failed with 19 or 21 collected. An approximate count ("about", "around", "roughly", "nearly", "almost",
  "approximately", "approx", "circa") has no edge to test and is now never judged; it is counted with the mentions that
  belong to something else, and changes no outcome.
- "Up to 5 tests run in parallel" failed with 20 collected. A ceiling is read only when the sentence ends right after
  "tests" or goes on to "in total", "exist", "collected" or "in the suite"; a ceiling on a count said to pass is not judged.
- Two claims with the same number and different limits ("The suite has 5 tests", "at most 5 tests") are both read.

## [0.5.21] - 2026-11-28, not tagged

### Added

- Dependency version claims (`burnish.verify.dependencies`), Campaign 2 part 5. A sentence that pins a package ("Pinned to
  requests==2.31.0", "requests is pinned to 2.31.0") or gives a floor ("Requires requests 2.31 or newer") is compared
  with the requirement `pyproject.toml` declares. A matching pin or floor backs it. Only a declared range that rules the
  README out contradicts it (the owner's choice A, support only). A range that allows the version, a package declared
  only as an optional dependency, an environment marker, a form the reader does not take and a package that is imported
  but not declared leave the claim not settled; a package nothing shows is not judged and stays on the census. A new
  census class, `dependency`, lists such sentences when nothing read them.

### Fixed

- "Pinned to requests 2.31.0" was read by the git-pin check and failed a correct README with "pyproject.toml pins no git
  dependency". A pin sentence that names a declared package that is not a git pin is now left to the new check.
- The git-pin check read a quoted example ("Pinned to v9.9.9") as the README's own claim. A quotation is not a claim, as
  in every other check; it is now skipped. Found while writing this release, when the README's own examples failed it.

## [0.5.20] - 2026-11-28, not tagged

### Changed

- The test-count and absolute checks (`claims.py`) and the pin and dependency checks (`drift.py`) moved into
  `burnish.verify`, beside the Python version and platform checks. No behavior changed: the tests differ only in the
  import lines, and all 51 planted repositories give the same result as in 0.5.19 (46 catches, 1 miss, 0 false alarms).
  Code that imported `burnish.claims` or `burnish.drift` must import `burnish.verify.claims` or `burnish.verify.drift`.

## [0.5.19] - 2026-11-28, not tagged

### Added

- Platform claims (`burnish.verify.platform`), Campaign 2 part 4. A sentence that says the whole program runs on, is
  tested on, or does not run on Linux, macOS or Windows is compared with the Operating System classifiers and the
  runners of every CI job that runs the project (read through matrix values, include and exclude). Both can only
  support; a system they do not list is EVIDENCE_INSUFFICIENT. A denial alone is NOT_CHECKED. A README that says both
  that the program runs on a system and that it does not is EVIDENCE_CONTRADICTS on both lines, each naming the other,
  basis "inferred", without saying which is wrong (the owner's choice A of 2026-11-28). Another subject, a pronoun,
  history, wishes, questions, conditions, scoped claims, quotations, headings, tables and blockquotes are not read.
- `tests/test_platform_claims.py` (30, the first 23 written failing first, the rest with the fixes red-teaming found) and three planted repositories, catch-15,
  hard-18 and trap-18, which await independent verification. Score 51 repositories, 46 catches, 1 miss, 0 false alarms.

### Fixed

- A sentence a check read took every other sentence on its README line off the census; now only the sentence that
  holds the clause read leaves it, for the Python version and platform checks. Found by red-teaming this change.

### Changed

- Three tests that asserted Burnish's line 44 was still unread for the platform class now assert it is read, and the
  census test's critic run swaps the two platform sentences, which now clash, for two about another subject. The census
  on Burnish's README lists 8 sentences (was 9).

## [0.5.18] - 2026-11-28, not tagged

### Changed

- Warden pin (the `finisher` extra) `0875be47808b3b7e2f1f99f9666d8b1441a2410c` ->
  `a0a8e36d8d672fe3f7f5be12445a18dd343e0ac0` (version string still 1.0.0, seat contract still "1"), the owner's choice
  for item 1.6. CNS's `stack` job requires every released repository to pin Warden the same way as the circuit, which
  pins `a0a8e36`. Between the two commits Warden changed only its ghost_tools pin and its docs and CI; no Warden module
  changed. The CNS pin was already `v4.2.0` (0.5.12). No Burnish code changed.

## [0.5.17] - 2026-11-28, not tagged

### Fixed

- A `try` around an import whose handler stops the program (raise, sys.exit, exit, quit, os._exit) no longer makes the
  package optional (the owner's choice A of 2026-11-28, with its note C). At start the package now counts as loaded, so
  "the tool runs without warden installed" is contradicted when the program quits without Warden; it was SUPPORTED.
  Inside a function such a route is deferred, so the claim is not settled. A handler that goes on (a fallback, a
  message, a return), or stops only under a condition, is still a guard, so a guard still wins over the function it
  sits in. Found by red-teaming the guard rule.
- `tests/test_guard_that_stops.py` (6, written failing first) and one planted repository, catch-14, which awaits
  independent verification.

## [0.5.16] - 2026-11-28, not tagged

### Fixed

- Four planted repositories corrected after an independent review of the twelve entries added in 0.5.13 and 0.5.15
  (`docs/PLANTED.md`): trap-16's README sentence now matches its code, and hard-15, trap-15 and trap-17 carry a project
  version later than every version their history names. The answer key and the score are unchanged; the twelve entries
  no longer await independent verification.

## [0.5.15] - 2026-11-28, not tagged

### Added

- Python version claims are checked (Campaign 2, part 3 of the 9.5 mission; the owner's choice A of 2026-11-27), in the
  new stage `burnish.verify.pyversion`. A README clause that says the program works on, is tested on, or does not support
  named Python versions (a minimum such as "3.11 or newer", "3.11+" or ">= 3.11"; a range; a list) is compared with
  requires-python, the Python classifiers and the python-version values of every matrix in `.github/workflows`. Only
  requires-python, which pip enforces, may contradict a claim: a works claim is contradicted when pip refuses a version
  it names, a cap below a minimum's open end included. The classifiers and CI can only support; a version missing from
  them leaves the claim EVIDENCE_INSUFFICIENT. A denial and a tested claim are never contradicted. Every verdict says that
  pip enforcing a range does not show the program works on each version, and its basis is "inferred".
- A sentence the new check reads leaves the census for the python-version class.
- A line made only of badges is read badge by badge, each alt text on its own line, so "Python 3.11+" in a badge is a claim
  with the badge's line.
- `tests/test_python_version_claims.py` (23 tests), written and failing before the change, and three planted
  repositories (catch-13, hard-17, trap-17), which await independent verification.

### Changed

- `tests/test_claims_census.py`: its demo tree now declares requires-python, and two tests expect the Python version
  sentence to be read rather than listed, as this part requires. No assertion about any other class changed.

## [0.5.14] - 2026-11-27, not tagged

### Added

- A census of claim-like sentences no check reads (Campaign 2, part 2 of the 9.5 mission; the owner's choice A of
  2026-11-27), in the new stage `burnish.verify.census`. A present-tense README sentence that holds a word of one of eight
  classes (python-version, platform, performance, security, compatibility, feature-completion, build-deploy, coverage) and
  a claim verb is listed under "Claim-like, not read" in the `burnish critic` report, with its line, unless a check read
  that class on that sentence. Headings, history, dated sentences, wishes, rules, quotations and reported speech are left
  out. The list changes no outcome. `CriticReport.unread` holds it.
- `tests/test_claims_census.py`, written and failing before the change.

### Fixed

- The method line of an absolute-claim row named five phrases while seven were matched ("100% secure" and "fully tested"
  were missing). It is now written from the list the matcher uses.

## [0.5.13] - 2026-11-27, not tagged

### Added

- Claims verification in stages (Campaign 2 of the 9.5 mission), in the new package `burnish.verify`: extraction
  (`sentences`), identification and normalization (`identify`), comparison (`evidence`), verdict (`verdict`, `judge`),
  with presentation left to the critic. Each stage is tested on its own.
- Six verdict states: CLAIM_IDENTIFIED, EVIDENCE_FOUND, EVIDENCE_SUPPORTS, EVIDENCE_CONTRADICTS, EVIDENCE_INSUFFICIENT
  and NOT_CHECKED. Every row of the `burnish critic` report now ends with a `Verdict:` line giving its final state and the
  trail that led to it. A contradiction without evidence that was read, or with the basis "none", cannot be made: the
  type refuses it, so absence of evidence is never falsity.
- A new claim kind, `requires`: a sentence that says the program needs a package ("every command imports Warden and
  stops without it") or runs without one ("the tool runs without requests installed"). It is judged by following the
  imports from the entry points in `[project.scripts]` the way Python would at start, sorting each route to the package
  into loaded at start, behind a guard that expects the import to fail, or inside a function with no guard (the owner's
  choice B of 2026-11-27: a complete reading of what loads at start may contradict a claim). A contradiction needs a
  complete reading: every module on a route parsed, no import by name, no unguarded import inside a function. Otherwise
  the claim is EVIDENCE_INSUFFICIENT. A claim about one part with nothing said about the rest, or whose subject is only a
  pronoun, is NOT_CHECKED: it is listed under "Identified, not checked" and changes no outcome.
- Nine planted repositories (`tests/planted/`), each written and failing before the change that makes it pass, and
  `tests/test_claims_verification.py`.

### Fixed

- The false negative Campaign 2 started from: 0.5.11's README said every command imports Warden and stops without it,
  false since 0.5.0, and the critic passed it. The cause: the critic read no claim that a program needs a package, only
  test counts, five absolutes, pins and "no dependencies" sentences, so the sentence was never a claim and the report
  gave no sign it had been skipped. The sentence is now EVIDENCE_CONTRADICTS against Burnish's own tree.
- True dependency sentences called contradicted: "No runtime dependencies besides CNS", "Apart from CNS, there are no
  runtime dependencies" (an exception named with besides, except, apart from, aside from, other than or beyond) and "not
  dependency-free" (a denial).
- A test count dated after the number ("all 30 tests pass as of v0.3", "passed on 2026-01-04") was judged as a claim
  about the suite now.
- Absolutes written other ways were missed: "100 % coverage" (a space before the sign), "100% secure" and "fully
  tested" are now read; a phrase in single quotation marks is mentioned, not claimed.

## [0.5.12] - 2026-11-27, not tagged

### Changed

- CNS pin `v4.1.0` -> `v4.2.0` (`670246fe5006ae15757f90e48350f57b53c56414`), the owner's choice, matching the circuit
  repositories' repin of 2026-11-26. CNS 4.2.0 adds `Evidence.edit_sources`, which Burnish does not read.
- Warden pin (the `finisher` extra) `26d8128ecd75c841125128533812763385dc7497` ->
  `0875be47808b3b7e2f1f99f9666d8b1441a2410c`, the head of Warden's `main` (version string still 1.0.0, seat contract
  still "1"). Needed with the CNS move: the old Warden commit pins CNS `v4.1.0`, so the two could not be installed
  together. Warden's apply, text and guard modules are unchanged between the two commits, so the finisher's
  whole-text `replace` (0.5.11) is applied as before. No Burnish code changed.

## [0.5.11] - 2026-11-27, not tagged

### Fixed

- A finishing proposal could overwrite a change made after it (Campaign 3 of the 9.5 mission). Every edit was a `write`,
  which Warden applies whatever the file holds. An edit to a file that exists is now a `replace` of the file's whole
  text as read, which Warden applies only when that text is still there; a later edit or delete is refused, and through
  the tag team the whole finish is put back. A `write` is used only where there was no text to match (a new README, an
  empty file).

### Added

- `Burnish.records`: one `EditRecord` per proposed edit (SHA-256 of the text read and proposed, changed line ranges,
  reason, protected-path decision, scope, baseline), also written into the proposal's `architectural_reason`.
  `Burnish.stale(target)` names every file changed, deleted or created since the proposal.
- One boundary before every proposal: an edit that is absolute, lands outside the target, is protected, or is under a
  link is dropped, with the reason in the notes, whichever part of the finisher made it. An absolute or climbing path
  is judged by its spelling before any link is looked at: on macOS `/etc` is itself a link, and CI there gave the wrong
  reason until it was.
- `tests/test_finisher_write_safety.py`: the read-only proof's checks applied to `finish` (the preview and every call
  Warden makes, both scopes, in process and as a real process), 23 planted write mechanisms blocked inside and outside
  the tree, concurrency, deletion, CRLF and BOM through the real Warden apply, determinism, the boundary, and a source
  search for write calls. Left out on Windows, where Warden cannot run.

## [0.5.10] - 2026-11-26, not tagged

### Added

- CI runs the Python job on Windows (`windows-2025`) and macOS (`macos-15`) as well as Linux, on Python 3.11, 3.12 and
  3.13, every step in bash (items 27 and 28 of the remediation plan).
- `tests/conftest.py` leaves out, on Windows only, the tests that need Warden: five files and ten single tests, named, not
  skipped. Warden locks files with `fcntl`, which Windows lacks, so it cannot be imported there and `finish` cannot run;
  on Windows Warden is blocked outright so the result does not depend on the order files are collected in. The owner's
  choice: run everything else on Windows.
- `tests/test_windows_list.py`: every test file that imports Warden or the finisher at the top is on the list, and each
  entry fails with Warden blocked and passes with it installed. The Windows job shows no unlisted test needs Warden.
- `tests/test_read_only.py`: no command may refuse the everything tree, so the read-only proof reads something on each
  system.

### Fixed

- Tests that assumed Linux: a lowercase `readme.md` was checked with a lookup that a case-insensitive file system (macOS)
  answers for `README.md` too; a README was written with the system's line endings where the test meant exact bytes; the
  sample tree's links used a forward slash, which Windows does not resolve, so every command refused the tree there; and
  the planted permission change was one Windows does not record.
- The one critic test that needs Warden imports it inside the test, so the other critic tests run without Warden.

## [0.5.9] - 2026-11-26, not tagged

### Added

- A proof that the read-only commands write nothing (item 19 of the remediation plan, narrowed to every command but
  `finish`). `tests/test_read_only.py` runs `check`, `critic`, `readme-critic`, `inspect`, `readme`, `cns`, `criteria` and
  `languages`, with their options, on every planted repository, every CNS example tree and one tree holding a bit of
  everything (metadata, PROVENANCE, a file that is not UTF-8, hidden files, an empty folder, links, a read-only file).
  Two checks watch each run: a before-and-after record of every file, folder and link in the tree (kind, permissions,
  size, modification and change times, contents or link target; access times are left out), and an audit hook that
  blocks and records any attempt anywhere on the machine to open a file for writing, create, rename, delete or change a
  file or folder, or start another program (the owner's choice: no write anywhere, not only inside the tree). Each
  command also runs once as a real process under the before-and-after check. A test fails if a new command is added
  without being named read-only or out of scope, and planted writes of each kind show that both checks catch what they
  are meant to. No write was found. Proven on Linux; `finish` is not covered.

## [0.5.8] - 2026-11-26, not tagged

### Fixed

- `burnish cns` decides from evidence (items 16 and 17 of the remediation plan). It parses each Python file for imports of
  cns (`import cns`, `from cns`, `importlib.import_module("cns...")`), keeps test files and optional imports apart, and
  reads pyproject.toml for the project's name and any dependency on cns, runtime or optional. A project named cns is CNS
  (no action); no import outside the tests and no dependency is no action; an import without a dependency, or a dependency
  without an import, is defer; both is an adapter. A mention in a README, a comment or a string, an import in a test and
  the folder's name decide nothing. The `composition-engine` special case is gone. Internal convergence is never
  recommended from these readings (the owner's choice); the adapter's reason says what evidence it would take.
- Each recommendation carries its provenance (evidence with file and line, method, what was not inspected, reason) and
  what would change it; `burnish cns` prints them as `evidence`, `provenance` and `would_change`.

### Added

- `tests/test_cns_examples.py` (item 18): eleven example trees with known answers, each run in four differently named
  folders, checked for the answer, for no internal convergence, for no writes, and for the evidence listed.

## [0.5.7] - 2026-11-26, not tagged

### Added

- `docs/validation/2026-11-26/HUMAN_REVIEW.md`: the owner's review of the README side of the outside run (item 33): 14
  questions, agreement with the AI reviewer on all 14. `docs/VALIDATION.md` names the reviewer and says the `check` sample
  is still reviewed by the AI model only.

### Changed

- `docs/REMEDIATION_PLAN_v2.md`: item 33 done for the README side.

## [0.5.6] - 2026-11-26, not tagged

### Fixed

- `check` no longer asks for a docstring on an `@overload` stub (`@overload`, `@typing.overload`): it is a signature for
  type checkers and by convention has none. Found in the outside run: 20 findings in requests and urllib3.
- `check` no longer reports a CapWords function that a decorator named like a class turns into an object, such as
  `@_SpecialForm def Self`: PEP 8 asks public names to reflect usage. Found in the outside run: 13 of the 17 PY-NAME
  findings in typing_extensions.
- The critic reads "100% test coverage", and the same with code, line, branch or statement in the middle, as the
  "100% coverage" absolute. Found in the outside run (urllib3).

### Changed

- The outside run's five repositories were checked again with these fixes; the outputs are in
  `docs/validation/2026-11-26/` as `<repository>.check-0.5.6.txt` and `<repository>.critic-0.5.6.txt`.
- `tests/planted/hard-12-coverage-with-a-word-inside.txt` is no longer a recorded miss.

## [0.5.5] - 2026-11-26, not tagged

### Changed

- The brochure rule no longer decides the claims critic's outcome (the owner's choice, after the outside run in
  `docs/VALIDATION.md`, where it was the only cause of all three FAILs). A README with a brochure word, or a pip install
  line and no "does not", now gets a note under "What is still ugly" that names the word and its line and says it does not
  change the outcome; the README critic's `RM-LIMITS` judges the same thing. A FAIL now means evidence contradicts a claim
  or the tree breaks a rule. The report no longer has a `readme-shape` row.

### Added

- `tests/planted/trap-13-brochure-readme.txt`, and a test that a brochure README with nothing contradicted passes.
- The critic's output on the five outside repositories after the change, in `docs/validation/2026-11-26/`: all PASS.

## [0.5.4] - 2026-11-26, not tagged

### Added

- `docs/VALIDATION.md`: the first outside validation (items 32, 33 and 35 of the remediation plan). Burnish 0.5.3 was run
  blind on five popular Python libraries (typing_extensions, idna, urllib3, charset_normalizer, requests), chosen by a rule
  written before any run from the PyPI top-downloads list. Their outputs, commits and the selection walk are in
  `docs/validation/2026-11-26/`. The review is by an AI model and is marked as such; item 33's human review is still open.
- `tests/test_validation_records.py`: every record `docs/VALIDATION.md` links exists, and each run has its three outputs
  and names each repository's commit.
- `tests/planted/hard-12-coverage-with-a-word-inside.txt`: "100% test coverage", missed in the outside run, recorded as a
  miss.

### Changed

- README Known defects: four found by the outside run (the brochure rule behind every FAIL, the missed absolute, PY-DOC on
  `@overload` stubs, PY-NAME on names fixed by another standard). No code changed.
- `docs/REMEDIATION_PLAN_v2.md`: items 32 and 35 done, 33 has its first, AI, review.

## [0.5.3] - 2026-11-26, not tagged

### Fixed

- The claims critic reads claims better (item 13 of the remediation plan), measured against the planted-defect
  collection: from 17 catches, 10 misses and 3 false alarms to every planted defect caught and no false alarm.
  - A count in a table cell (`| Tests | 40 tests |`) is read.
  - "not just", "not only", "without exception", "no doubt" and "no one disputes" no longer make a claim a denial, and a
    colon or semicolon ends the clause a denial is looked for in ("it is not small: it has 30 tests").
  - "If you clone it," and other conditions addressed to the reader no longer make a claim a wish.
  - "as of today" and "as of this release" are not history, and "now", "currently" or "today" after a past word brings the
    sentence back to the present ("the suite was rewritten; it now has 30 tests").
  - A test count or an absolute inside double quotation marks is a mention, not a claim.
  - A count after a named part ("the parser module has 3 tests") counts that part, not the suite.
  - "depends on nothing" and "Dependencies: none" are read as saying a package needs nothing else.

### Changed

- The planted-defect collection: three hard repositories held two sentences making one complaint, which the critic reports
  once. One was split in two and two had a number changed, so each planted line is scored alone. Two traps were added to
  check that the new reading does not go too far. It now holds 33 repositories.
- `docs/REMEDIATION_PLAN_v2.md`: item 13 is done.

## [0.5.2] - 2026-11-26, not tagged

### Added

- `tests/planted/`: the planted-defect collection (item 34 of the remediation plan). Thirty small repositories, each one
  text file with an answer key: ten with plain defects, ten honest traps, and ten hard cases (tables, headings,
  blockquotes, negation). `tests/test_planted.py` unpacks each into a scratch folder, runs the claims critic with the suite
  result the key gives, and scores catches, misses and false alarms. The key records today's misses and false alarms, and
  a result that differs from it in either direction fails, so a regression is caught and an improvement is recorded.
- `docs/PLANTED.md`: what the collection holds, how it is scored, and today's totals, which a test holds to the key.

### Changed

- `docs/REMEDIATION_PLAN_v2.md`: item 34 is done; item 13 is next, measured against the collection.

## [0.5.1] - 2026-11-26, not tagged

### Changed

- The README describes Burnish as a Python checker with written standards for Rust and C++23 (Campaign D of the
  remediation plan; the owner chose this over building Rust and C++23 checkers). The roadmap says those checkers are not
  planned. No code changed.

### Fixed

- The README's role section still said Burnish depends on Warden; since 0.5.0 Warden is the `finisher` extra.

### Added

- `docs/REMEDIATION_PLAN_v2.md`: the remediation plan with each item's status as of this release.

## [0.5.0] - 2026-11-26, not tagged

### Changed

- Warden is no longer a runtime dependency. It is the `finisher` extra (`pip install "burnish[finisher] @ git+..."`), at
  the same pinned commit, `26d8128ecd75c841125128533812763385dc7497` (Warden 1.0.0). A plain install brings only CNS.
  The `dev` extra includes `finisher`, so the suite still tests the finisher. Anything that installs Burnish and uses
  `burnish finish` or `burnish.finisher` must now ask for the extra. This is why the version is 0.5.0.
- The command-line tool loads the finisher only for `burnish finish`. Every other command (`check`, `critic`,
  `readme-critic`, `inspect`, `readme`, `cns`, `criteria`, `languages`, `--version`) runs without Warden installed.
  Before, each of them failed with an import error. `burnish finish` without Warden says what is missing and exits 2;
  the exit-code table says so.

## [0.4.4] - 2026-11-26, not tagged

### Fixed

- A README pin or dependency claim in a tree with no `pyproject.toml` is reported once per kind as `unchecked`, and the
  critic ends INCOMPLETE (exit 4) instead of PASS. `readme-critic` lists it under the claims the tree cannot back, so it
  exits 1 on such a README, as it already did for a broken `pyproject.toml`.

### Added

- A release-hygiene test: every git pin's ref (full commit or release tag) must be named in the CHANGELOG, so a pin
  cannot move without an entry.

## [0.4.3] - 2026-11-26, not tagged

### Fixed

- A README Burnish compiles for a repository that has none (by the finisher, or as the `burnish readme` draft) no longer
  states the package version or a count of Python modules. It says the version is the one `pyproject.toml` declares, and
  WHAT IS IMPLEMENTED points at the module list under ARCHITECTURAL STORY. The compiled README is now tested against the
  same sibling-repository patterns as the generated section. This closes the Known defect about it.

## [0.4.2] - 2026-11-25, not tagged

### Changed

- `burnish critic` ends INCOMPLETE (exit 4), not PASS (exit 0), on a tree whose `pyproject.toml` is there but cannot be
  read, even when the README makes no pin or dependency claim. The problem is listed under Unsupported as well as
  UNKNOWN. A tree with that and a contradiction still ends FAIL.

## [0.4.1] - 2026-11-25, not tagged

### Added

- Every row of the `burnish critic` report carries its provenance (`Claim.provenance`, a `burnish.provenance.Provenance`)
  and the report prints it under the row: the claim and the file and line that state it, the evidence as files and lines
  (or what was handed in, for a suite result or a `--collected` count), the method, whether the evidence is direct,
  inferred or none, what was not inspected, and the reason for the verdict. Line numbers are the file's own, after any
  generated section and with CRLF line ends. `Claim.kind` says what was checked.
- A Python file that does not parse, a `pyproject.toml` that cannot be read, a suite that is not green, a brochure README
  and a living README on a retired tree are now rows of the report too, each with the line it rests on. The outcome and
  exit code do not change. The generated README section and the finisher's notes leave these rows out, as before.

### Changed

- In the printed report a row with provenance no longer repeats its note after a dash on the first line; the note is the
  `Reason:` line under it.

## [0.4.0] - 2026-11-25, not tagged

The minor version moves because exit codes change, which can break a script that reads them.

### Changed

- `burnish critic` ends with one of three outcomes, shown as `Outcome:` at the top of the report and held in a new
  `outcome` field of `CriticReport`: PASS (exit 0), FAIL when the evidence contradicts a claim or the tree breaks a rule,
  such as a file that does not parse or a suite that is not green (exit 1), and INCOMPLETE when nothing is contradicted
  but a claim could not be checked (new exit code 4). Before, both of the last two ended "This isn't good enough yet."
  with exit 1. `good_enough` stays and is true only for PASS. An earned 4 is kept when the report cannot be delivered.
- A README that says N tests pass is no longer left unremarked when a collected count allows it. A collected count is a
  count, not a result, so the claim is reported as unverifiable: `critic` ends INCOMPLETE and `readme-critic` exits 1.

## [0.3.29] - 2026-11-25, not tagged

### Changed

- An import inside a function no longer counts as optional (reverses that half of the 0.3.13 rule). A function may run on
  every use, so an undeclared module imported inside one leaves a claim that nothing else is needed `unconfirmed` and
  unsupported. It is not called a contradiction. Imports behind a `try` that expects them to fail, or under
  `TYPE_CHECKING`, stay optional; a module declared in an extra or named in the README is still fine. A README that makes
  such a claim over such an import now ends `burnish critic` and `burnish readme-critic` with exit 1.

## [0.3.28] - 2026-11-25, not tagged

### Fixed

- `burnish check` walks the tree with the same skipped-folder list and link rule as every other command
  (`files.python_files`). It had its own, shorter list, so it judged vendored, generated, fixture and environment
  folders the critic and the finisher skip, and it read `.py` files that are links. A dangling `.py` link is still
  reported (exit 2).
- A `pyproject.toml` that is present but is not valid TOML or not UTF-8 is no longer treated as absent. The claims critic
  reports each kind of pin or dependency claim as `unchecked` and unsupported, lists the problem under UNKNOWN, and
  `burnish inspect` gives it as `metadata_problem`; the compiled README draft says the version may be wrong.
### Changed (recorded late)

- After 0.3.27, with no entry here, the Warden pin moved to `5680f5c` (commit `8b59eb6`) and then to
  `26d8128ecd75c841125128533812763385dc7497` (Warden 1.0.0, head of Warden's `main`) with the CNS pin moving from `v4.0.0`
  to `v4.1.0` (commit `44a1613`). No Burnish code changed in those commits. They are recorded here so the CHANGELOG
  matches `pyproject.toml`.

## [0.3.27] - 2026-11-14, not tagged

### Changed

- The Warden pin moves from `0339c09a69497be2d2fc34d71872c8c8616c6668` (Warden 1.0.0) to `3ed76136a8ad8c8a78ea8aaec4c5350026073f97` (Warden 1.0.0, the head of Warden's `main` after its ghost_tools pin move; only pin text in Warden changed), in `pyproject.toml`. No Burnish code changed. Reason: `seat_pins` in the CNS `stack` job reports that the seats pin Warden at a different commit from the install file, and pip cannot install two commits of warden together. The version is bumped because the release-hygiene test requires an entry for the version and an empty Unreleased section.

## [0.3.26] - 2026-11-13, not tagged

### Changed

- The Warden pin moves from `0f84759675bb6f31329fd2302113aab6c5d87382` (Warden 0.16.6) to `0339c09a69497be2d2fc34d71872c8c8616c6668` (Warden 1.0.0, the commit `v1.0.0` is tagged on), in `pyproject.toml`. No Burnish code changed. The suite passes against it (663 passed). CNS stays at `v4.0.0`.

## [0.3.25] - 2026-11-12, not tagged

### Changed

- The Warden pin moves from `db210f94018575220ddebbd8e3139f4272d75ae0` to `b6d8ebb50f50c8c4d62a40a6bc66630f2c65d426`, the head of Warden's `main` after its second ghost_tools pin move (Warden 0.16.6 at both), because the CNS `stack` job needs every repository to name the same Warden commit. No Burnish code changed. Version 0.3.25 (`burnish/__init__.py`, `pyproject.toml`, README).

## [0.3.24] - 2026-11-11, not tagged

### Changed

- The Warden pin moves from `986f1d6ab1e103888a8b8a1c07706d4321dbc9c8` to `db210f94018575220ddebbd8e3139f4272d75ae0`, the head of Warden's `main` after its ghost_tools pin move (Warden 0.16.6 at both), because the CNS `stack` job needs every repository to name the same Warden commit. No Burnish code changed. Version 0.3.24 (`burnish/__init__.py`, `pyproject.toml`, README).

## [0.3.23] - 2026-11-11, not tagged

### Changed

- The CNS pin moves from `v2.3.0` (`41592fb7b6735abe140f745353c09ba3eed8e7a2`) to `v3.0.0` (`31cb6f568219ef62cf3748701c895aa086abf1b8`), spelled `cns @ git+https://github.com/wking53214/CNS.git@v3.0.0`. The Warden pin moves from `4869ca3ccb5433cf6bb448e20e43042aadcf389c` to `986f1d6ab1e103888a8b8a1c07706d4321dbc9c8`, the head of Warden's `main` after its CNS `v3.0.0` pin move (Warden 0.16.6 at both), because pip cannot install Warden at the older commit, which requires CNS `v2.3.0`, together with CNS `v3.0.0`. No Burnish code changed.
- Version 0.3.23 (`burnish/__init__.py`, `pyproject.toml`, README).

## [0.3.22] - 2026-11-11, not tagged

### Changed

- The Warden pin moves from 0.16.5 (`8704ee7c89e1536c6946132e4544c371cc82a4a2`) to 0.16.6 (`4869ca3ccb5433cf6bb448e20e43042aadcf389c`), which ignores `git replace` refs in every git call it makes. No Burnish code changed.
- Version 0.3.22 (`burnish/__init__.py`, `pyproject.toml`, README).

## [0.3.21] - 2026-11-11, not tagged

### Changed

- The Warden pin moves from `84cb89bbab94f09b32cb27ffd2c2ca21308d6cb4` to `8704ee7c89e1536c6946132e4544c371cc82a4a2`, the head of Warden's `main` on 2026-11-11 (Warden 0.16.5 at both; in `warden/` only docstrings and help text differ between them, and beside that Warden's own ghost_tools pin, its documents, its tests and its CI file). Reason: the `stack` job in CNS installs the circuit at each repository's head, and pip cannot install two commits of warden together; this repository named the older one. No Burnish code changed and no test was edited. The CI tested set and the CNS pin (`v2.3.0`) are not moved.
- Version 0.3.21 (`burnish/__init__.py`, `pyproject.toml`, README).

## [0.3.20] - 2026-11-04, not tagged

### Changed

- The Warden pin moves from 0.16.4 (`1a263fbefd164dff40b7064ab5381cda281694f2`) to 0.16.5 (`84cb89bbab94f09b32cb27ffd2c2ca21308d6cb4`), which refuses a pinned stack manifest that omits any of the five circuit members, WARDEN included. No Burnish code changed. The CI tested set and the CNS pin (`v2.3.0`) are not moved.
- README: the install line no longer says `main` is 0.3.10 (it was merged at 0.3.19).
- Version 0.3.20 (`burnish/__init__.py`, `pyproject.toml`, README).

## [0.3.19] - 2026-10-30, not tagged

### Fixed

- `burnish check` read every `.py` file with `errors="replace"`, so a file with a literal 0xff byte (which Python cannot compile) was repaired in memory and reported as "0 finding(s)", exit 0, while `burnish finish` on the same file said "not valid UTF-8". The file is now read strictly: an undecodable file is a `PY-PARSE` finding that says so, and `check` exits as it does for any finding (as the README already promised). `finish` is unchanged. Tests: `tests/test_undecodable_file.py`.

### Changed

- The Warden pin moves from 0.16.3 (`cb45681ea80f845fb8f23bb091bda7f587c6a547`) to 0.16.4 (`57f7bb7b12314f0ba30697cff9a846c749e3d606`). The CI tested set is not moved.
- README and `STACK.md`: the finisher is not described as running in the loop (Burnish is released from the circuit and Warden seats it only with `--finisher`); the Drafter is optional since the claim seat; the install-from-main line says main is 0.3.10 until the owner fast-forwards it; two `# type: ignore` remain, not one; the ledger gains one line each for 0.3.14 to 0.3.18 (pin moves).
- Version 0.3.19 (`burnish/__init__.py`, `pyproject.toml`, README).

## [0.3.18] - 2026-10-30, not tagged

### Changed

- The Warden pin moves from 0.16.2 (`df212db32c230a00cf4100038637be873262a816`) to 0.16.3 (`cb45681ea80f845fb8f23bb091bda7f587c6a547`). No Burnish code changed.
- `STACK.md` says the circuit is five repositories (ASSAY, ghost_tools, SWIZZLE, Warden, Judge), that any actor's real change enters through Warden's claim seat, that DRAFTER, BURNISH and WATCHER_MCU are released from the circuit, that a bare `--stack` still requires all six checkouts, and that every run declines eight Ghost checks (the count is eight because ghost_tools 1.10.11 lists the ledger as declined under `--no-ledger`, not because Warden declined a new check).
- The README status paragraph said "Warden 0.15.0 lets a pinned manifest leave Burnish out; until the pins move, the circuit still
  installs it." That is stale. It now says the circuit's manifest omits Burnish, that the explicit `--finisher burnish.finisher:Burnish`
  flow with a bare `--stack` still works and still needs all six checkouts, and that only a pinned manifest that omits Burnish, with a
  folder that lacks it, runs without it. The two places that present the finisher flow as supported are labelled the standalone, explicit
  flow. Roadmap item 4 (run the loop with Drafter and Burnish seated on a real repository) is marked superseded by the release. The
  self-hosting counts ("7 declined-check gaps", "does not cover Warden 0.13.10") are labelled dated records.
- Version 0.3.18 (`burnish/__init__.py`, `pyproject.toml`, README status line) and this entry.

## [0.3.17] - 2026-10-30, not tagged

### Changed
- Stage 3 wave 2 step 1: the Warden pin moves from 0.16.1 (`fade3ca5ee6435393d0588782929ff8de72f988f`) to 0.16.2
  (`df212db32c230a00cf4100038637be873262a816`), which refuses a `--stack` folder that holds a seat the pinned manifest omits
  even when `--claim-commit`, `--claim-diff`, `--drafter` or `--finisher` supplies the seat. No Burnish code changed and no
  test was edited.
- Stage 3 wave 2 step 2: version 0.3.17 and this entry.

## [0.3.16] - 2026-10-30, not tagged

### Changed
- Pin22 step 1: the CNS pin is the tag `v2.2.0` (`cns @ git+https://github.com/wking53214/CNS.git@v2.2.0`, comment
  `v2.2.0 = ce6bd05578a7a3e3cafa0cfa1e9a2cca8a5f171f`, a lightweight tag), from `v2.1.0`. The `cns` package at v2.2.0
  equals v2.1.0 except its version string. The Warden pin moves from 0.15.1 (`fe9c8b35778de680d04b2a57775ac6a6831f4799`)
  to 0.16.1 (`fade3ca5ee6435393d0588782929ff8de72f988f`). No Burnish code changed. Pre-existing test edited under the
  exact-behaviour rule, asserting the old pin text and nothing else changed:
  `tests/test_readme_ledger.py::test_the_readme_names_the_cns_pin_the_dependency_line_has`.
- Pin22 step 2: version 0.3.16 and this entry.
- Runs that seat this Burnish under Warden carried eight declined checks (`mutate`, `kernel`, `structure`, `tests`,
  `project`, `secrets`, `correlate`, `ledger`), not seven, once ghost_tools 1.10.11 listed the ledger as declined under
  `--no-ledger`. Burnish states no such count in its text and its code is unchanged. The README paragraph on the
  2026-10-22 and 2026-10-23 circuit run keeps what that run recorded.

## [0.3.15] - 2026-10-29, not tagged

### Changed
- Pin21 step 1: the CNS pin is the tag `v2.1.0` (`cns @ git+https://github.com/wking53214/CNS.git@v2.1.0`, comment
  `v2.1.0 = fde931ffa89aebec95647742256ad53033bd3d02`), from `v2.0.0`, and the Warden pin moves from 0.14.0
  (`68f2a955f486a8ebb230c4395c88f7e99ee47c48`) to 0.15.1 (`fe9c8b35778de680d04b2a57775ac6a6831f4799`). No Burnish code
  changed. Pre-existing test edited under the exact-behaviour rule, asserting the old pin text and nothing else changed:
  `tests/test_readme_ledger.py::test_the_readme_names_the_cns_pin_the_dependency_line_has`.
- Pin21 step 2: version 0.3.15 and this entry.

## [0.3.14] - 2026-10-29, not tagged

### Changed
- Step R1: the README says, in What this is and in Ceilings code cannot fix, that the owner released Burnish from the Horsemen
  circuit on 2026-10-29. Released means removed from the circuit and nothing else: no code, test, history or CI was changed.
  Burnish still works on its own (`burnish check`, `critic` and `readme-critic`). Warden 0.15.0 lets a pinned manifest leave
  Burnish out; until the pins move, the circuit still installs it. Burnish is free to be reborn elsewhere, as intent only.
- Version 0.3.14 and this entry. No pin changed.

## [0.3.13] - 2026-10-24

Found by the round-6 independent audit of the final release set (2026-10-23 and 2026-10-24). Each item was reproduced first.

### Changed
- Step 1: Warden is re-pinned from `b57b81e1c98333c43d422666c89a8fcf3ae6eaca` (0.13.9) to the full commit
  `9ecd1124e6c1b1c4ad7daed37b17f9009662dd9d` (Warden 0.13.10, not tagged). The `Warden.git` spelling and the CNS tag `@v2.0.0`
  are unchanged. The drift-test fixtures use the new commit and version.
- Step 2: `burnish/drift.py` reads `[project.optional-dependencies]`, PEP 735 `[dependency-groups]` and Poetry's groups. A pin or
  dependency that only an extra backs is no longer a contradiction: `claims_held_by_extras` reports it, the critic lists it as
  supported and says it holds for the optional dependency only, and `readme-critic` does not fail on it. A module imported only
  inside a function, behind a `try` that expects the import to fail, or under `TYPE_CHECKING` is optional. `burnish critic` exits 0
  on SWIZZLE 3f35dad and ghost_tools 5a9154d, where it exited 1 on both (the newer SWIZZLE 6853c92 and ghost_tools 3df51b3 were
  checked too). The same note found through two sentences is reported once.
- Step 3: a test count written with a comma, dot, space, apostrophe, underscore or non-breaking space between groups of three
  digits, with a k ("1k", "1.4K"), or as a number word from two to 999 is read. "1 374 tests pass" had been read as 374.
- Step 4: the critic's heading is "Claims critic: <target>"; `main()` leaves `sys.stdout` as it found it and the new `run()` is
  the process entry point (`[project.scripts]` and `python -m burnish.cli`); `check` reports a file nested too deeply to parse
  instead of crashing and `finish` says "is nested too deeply to tidy safely"; the README says links to directories are not followed.
- Step 5: the README's self-hosting paragraph cites the CNS repository's `docs/evidence/SELFHOSTING_2026-10-23.md` and what it
  recorded for Burnish (two runs, each ACCEPT, 7 declined-check gaps, 38 Ghost findings standing, none new), what that does not
  mean, and the SWIZZLE and JUDGE first-run failure that Burnish 0.3.12 fixed. It also says Ghost still reports findings here.
- Step 6: version 0.3.13, this entry and the README ledger.

### Added
- `tests/test_drift_extras.py`, `tests/test_count_forms.py`, `tests/test_small_fixes.py`, and three tests in
  `tests/test_readme_ledger.py` that hold the self-hosting numbers (copied as constants naming the evidence file).

### Existing tests edited
- Step 3: `tests/test_readme_ledger.py::test_the_worded_test_count_gap_is_still_open` held "ninety tests pass" as an open gap;
  it now holds "about a thousand tests pass" and asserts "ninety tests pass" is read.
- Step 4: `tests/test_cli_fail_closed.py::test_critic_still_reads_a_trivial_readme_beside_code` asserted the heading
  "# Poetry critic"; it asserts "# Claims critic".
- Step 1: `tests/test_drift.py` and `tests/test_block_has_no_snapshots.py`, the Warden commit and release strings only.

## [0.3.12] - 2026-10-23

### Changed
- The generated README section states no number that goes stale. It said how many tests passed, failed, errored and were skipped
  ("Warden ran the target's suite at the end of the loop: 1374 passed, ..."), how many findings Ghost still reported and of
  which kinds, how many change cycles ran, the measured counts inside the sentence that says a README's own count disagrees,
  and, inside a drift note, the pin commit, the pin tag and how many files import a module. It now says whether the suite was
  green or not green (and whether something failed, errored, was skipped or was expected to fail), which kinds of finding Ghost
  still reports, which checks never ran, and that a README count does not match the measured suite. A README critic gap whose
  reason holds a number (lines, bytes, code blocks) is written with its rule and plain reason and without the number. The
  command line keeps every detail it had: they are live there.
- Why: running the whole circuit over the circuit's own repositories on 2026-10-22 and 2026-10-23 showed that SWIZZLE and JUDGE
  each have a test that fails on a pass count in their README. The finishing change broke their suites, Warden put it back, and
  the finisher ended `FINISH_REJECTED` for both. The four repositories that were accepted kept a count that goes stale.
- Warden and CNS pins are unchanged.

### Added
- `tests/test_block_has_no_snapshots.py`: renders the section for representative facts and fails on a suite count, a Ghost or
  cycle count, a pin, a version or any other standalone number except the README author's own claimed count; and checks four
  cases against the union of the patterns that the README tests of ghost_tools, SWIZZLE, ASSAY, DRAFTER, JUDGE, WARDEN and
  WATCHER_MCU fail on (copied as constants, each naming its source test), with a control that the patterns fail on the old line.
  It was written first and failed before the fix.

### Existing tests edited
All because they asserted the exact text this release removes (the measured counts, the Ghost count) or relied on the pass count
changing the section. Nothing else about them changed.
- `tests/test_critic.py`: `test_a_green_suite_is_quoted_from_the_facts` (says green, no count),
  `test_the_critic_checks_a_readme_test_count_against_the_measured_suite` (the disagreement sentence).
- `tests/test_finisher.py`: `test_through_warden_the_code_is_tidied_and_the_readme_keeps_the_authors_words`,
  `test_the_review_section_quotes_the_measured_suite` (green, no count), `test_ghost_findings_are_summarised_not_listed` (kinds, no
  count).
- `tests/test_second_red_team.py`: `test_skipped_tests_are_not_a_disagreement_unless_the_readme_says_none_are_skipped` (skips
  noted, not counted); `test_a_mixed_ending_readme_with_a_block_keeps_every_line_ending_when_the_block_changes` and
  `test_a_block_that_ends_the_file_without_a_final_newline_stays_that_way` (they changed the pass count to make the section change;
  they now make the suite fail, which still changes it).
- `tests/test_stable_and_careful.py`: `test_the_generated_section_is_replaced_only_between_its_markers` (same change of input),
  `test_a_readme_that_claims_more_tests_than_were_measured_is_told_so_and_left_as_written`,
  `test_an_unsupported_readme_is_not_converted_and_no_markdown_one_appears`, `test_through_warden_a_second_finish_proposes_nothing`
  (the disagreement sentence).
- `tests/test_readme_ledger.py` (added in 0.3.11): the check that no test is expected to fail matched the text `xfail` inside the
  field name `xfailed`; it now looks for the pytest marker or call, which is what the README sentence it guards is about.

## [0.3.11] - 2026-10-22

### Changed
- CNS is re-pinned from the tag `v1.9.0` to the tag `v2.0.0`, spelled
  `cns @ git+https://github.com/wking53214/CNS.git@v2.0.0` with the comment
  `# v2.0.0 = b13e5d2f9e0e4291725f82794b89117c3d840ac1` (the annotated tag peels to that commit). In a fresh environment on
  3.11, 3.12 and 3.13 the installed `cns` records the requested revision `v2.0.0` and that commit, and the suite passes against
  it with no change to Burnish's source. Burnish imports `cns.seat`, `cns.suite`, `cns.epistemic` and `cns.defect`, and not
  `cns.stack`.
- Warden is re-pinned from `380894f0304ef40587dd29efd41b4ceccf94a5d3` (0.13.8) to the full commit
  `b57b81e1c98333c43d422666c89a8fcf3ae6eaca` (Warden 0.13.9, not tagged). The `Warden.git` spelling is unchanged. Burnish pins
  no other circuit repository, so nothing else moved. `pip install -e ".[dev]"` resolves and `pip check` is clean on all three
  Pythons.
- The README is rewritten around what works (each line names a test, a CI job or a command), what does not work or is not
  proven, the open defects, the ledger of what broke and how it was fixed, self-hosting, and the limits of one young
  repository. The content that was already true was kept.

### Fixed
- The README listed "the tidy still reaches test files" as a known defect. It is false: the finisher never proposes a test file,
  and `tests/test_second_red_team.py::test_a_protected_file_is_never_proposed_even_for_whitespace` holds that. The line is gone.
- The README said nothing is called `IMPLEMENTED` unless Burnish enforces it. The criteria `R5`, `R7` and `R9` are `IMPLEMENTED`
  with Warden as their owner; the sentence now says what the tests check.
- The README said no tests are skipped. Some tests in `tests/test_cli_delivery.py` carry conditional skip markers; none was
  skipped in the CI runs or the release runs. The README now says that.
- The README said the rules were cut to headings in one edit in Warden. That could not be verified and is replaced by Warden's
  commit `81cd431`, whose message supports it.

### Added
- `tests/test_readme_ledger.py`: the required README sections exist and are in order, no marketing word or dash comes back,
  every test the README names exists, the ledger's versions and dates are CHANGELOG headings, the named CI jobs exist, the eight
  Python checks and three README tiers equal the code, the Rust release equals the toolchain file, `STACK.md` does not call CNS
  private, and the worded test-count gap the README lists as open is still open.

### Existing tests edited
- `tests/test_drift.py`: the CNS tag in the fixture pyproject and in the README sentence it asserts (`v1.9.0` to `v2.0.0`, step
  1), and the Warden commit and release strings (`380894f` and 0.13.8 to `b57b81e` and 0.13.9, step 2). Nothing else about the
  tests changed.

## [0.3.10] - 2026-10-22

### Changed
- Warden is re-pinned from `1636e1a21f124eedbf6e158db95dc75344f4308d` (0.13.7) to the full commit
  `380894f0304ef40587dd29efd41b4ceccf94a5d3` (Warden 0.13.8, not tagged). The `Warden.git` spelling and the CNS tag
  `@v1.9.0` are unchanged. The drift-test fixture and the strings it asserts use the new pin.
- `.github/workflows/ci.yml` has a top-level `permissions: contents: read`, so no job runs with the repository's default
  token. The actions stay pinned to full commits, and a new test in `tests/test_release_hygiene.py` fails without the block or
  if a job widens it.
- `burnish critic` on a folder that holds a README and no Python files now exits 2 and says there is nothing to check. It
  exited 0 with "the artifact's story is consistent" for a bare `# hi` README or one that is not UTF-8, a verdict that compared
  the README with nothing, while an empty folder already exited 2. `readme-critic`, `inspect`, `readme`, `cns` and `finish`
  still accept a README with no Python.

### Fixed
- `burnish readme-critic . --tier over-the-top | head -3` ended in a `BrokenPipeError` traceback (exit 1, or exit status 120
  when Python's output is buffered), and the same happened for every command that prints. A closed standard output was a
  silent exit 0 and a full device was a traceback. Now no command ends in a traceback for any of them, `--version` and `--help`
  included. When the reader of a pipe went away, one line on stderr says so and the exit code stays the one the check earned.
  For any other failure to write standard output, one line says why; an earned 1 or 2 is kept and an earned 0 becomes the new
  exit code 3, "the report could not be delivered". The README's exit-code table lists it, and a test keeps the table equal to
  the code.

### Added
- `tests/test_cli_delivery.py` runs each printing command against a closed pipe, a closed descriptor and a full device, in
  a real process with Python's output buffered and unbuffered, plus in-process cases. It fails on the code before this release.

### Existing tests edited
- `tests/test_drift.py`: the Warden commit and release strings (the pin).
- `tests/test_cli_ops.py::test_every_documented_code_is_returned_by_some_run`: it asserts that the documented exit codes are
  exactly the codes some run returns, so it gains the one run that returns the new code 3.
- `tests/test_cli_fail_closed.py::test_critic_and_inspect_accept_a_readme_with_no_python`: its `critic` line now expects exit 2
  instead of 0 or 1, and the test is renamed `test_inspect_accepts_a_readme_with_no_python_and_critic_refuses_it` to stay true.

## [0.3.9] - 2026-10-21

### Changed
- Warden is re-pinned from `0c1ea567f0b69586cfd735f82260774aec9552bb` (0.13.6) to the full commit
  `1636e1a21f124eedbf6e158db95dc75344f4308d` (Warden 0.13.7, not tagged). The `Warden.git` spelling and the CNS tag
  `@v1.9.0` are unchanged. The drift-test fixture and the strings it asserts use the new pin; `tests/test_drift.py` is the
  only existing test file edited, and only for those values.
- The Rust and C++23 CI jobs run on `ubuntu-24.04` instead of `ubuntu-latest`.

### Fixed
- `STACK.md` called CNS private. It is public: an unauthenticated request returns 200 and CI installs it without a token. The
  README never made that claim.
- The C++ gate was described as `g++ -std=c++23 -Wall -Wextra -Wpedantic -Werror` (`burnish languages`) and
  `g++ -std=c++23 -Werror` (README table). CI runs cmake, and `exemplars/cpp23/CMakeLists.txt` sets `CMAKE_CXX_STANDARD 23`
  with `-Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror`. `burnish languages`, the README table and
  `docs/languages/cpp23.md` now say that, and a new test fails if they stop naming the flags `CMakeLists.txt` sets.

### Added
- `exemplars/rust/rust-toolchain.toml` pins Rust 1.99.0 with clippy and rustfmt, the release the runner image used by the
  last green run ships (from the image manifest; the job log does not print it). The Rust job installs it, prints the
  `rustc`, `cargo` and `clippy` versions, and fails if `rustc` is not that release. `cargo clippy -D warnings` is kept.
  `rust-version = "1.74"` in `Cargo.toml` stays as a declared minimum and is documented as not tested by CI.
- The C++23 job prints the g++ and cmake versions and fails unless the g++ major version is 13 and the cmake major
  version is 3. Only the major version of cmake is asserted because the runner's cmake changed between CI runs (3.28.3,
  then 3.31.6) while the build and its warnings stayed the same.
- "Bumping the toolchain pins" in the README says how to move either pin. Tests in `tests/test_release_hygiene.py` check
  the pins, and one in `tests/test_docs_in_sync.py` checks the C++ flags named in the docs.

## [0.3.8] - 2026-10-21

### Changed
- CNS is re-pinned from the full commit `da18e411743d4e3b0e783105394d845fb1c16746` to its release tag, spelled
  `cns @ git+https://github.com/wking53214/CNS.git@v1.9.0` (the tag peels to that same commit).
- Warden is re-pinned from `decc3c3b5af479ad0eef3df4d66dbcb21e90897c` (0.13.5) to the full commit
  `0c1ea567f0b69586cfd735f82260774aec9552bb` (Warden 0.13.6, not tagged).
- The drift tests use the same pins in their fixture pyproject. The test that checks the git dependencies now expects a
  full commit for Warden and a release tag for CNS.

## [0.3.7] - 2026-10-21

### Changed
- Warden is re-pinned from `36e98433f4928b7d12905f02b56e55ee1943b56e` (0.13.4) to the full commit
  `decc3c3b5af479ad0eef3df4d66dbcb21e90897c` (Warden 0.13.5, not tagged).
- CNS is re-pinned from `5252ceebe98185f7be81212d988055ccf9884568` (v1.8.0) to the full commit
  `da18e411743d4e3b0e783105394d845fb1c16746` (v1.9.0).
- The drift tests use the same Warden and CNS releases and commits in their fixture pyproject.
- `main` (`ef5e4ef`) was already contained in this branch, so no new merge was needed.

## [0.3.6] - 2026-10-21

### Changed
- Warden is re-pinned from `580f659...` (0.13.3) to the full commit `36e98433f4928b7d12905f02b56e55ee1943b56e` (Warden 0.13.4,
  not tagged). Warden still pins CNS to the same commit as Burnish (`5252cee...`, v1.8.0), so `pip install -e ".[dev]"`
  resolves in a fresh environment with `pip check` clean and without `--no-deps`.
- The drift tests use the same Warden release and commit in their fixture pyproject.
- `main` (through `ef5e4ef`, PRs #17 and #18) is merged into this branch. From PR #17: a retired repository named
  `composition-engine` is `NO_ACTION`, not `ADAPTER`, in `cns_boundary`, with its test. PR #18 pinned Warden 0.12.0 and CNS
  `v1.9.0`; this branch keeps the Warden 0.13.4 commit and the CNS v1.8.0 commit that Warden 0.13.4 itself pins, because
  CNS `v1.9.0` conflicts with that Warden pin in a single environment. Both pins stay full commits.

## [0.3.5] - 2026-10-21

### Fixed
- A broken symbolic link with a README name (`README.md` and the other names Burnish looks for) is no longer read as "no
  README". `critic`, `inspect`, `readme`, `cns` and `finish` now exit 2 with "broken symbolic link", as `readme-critic`
  already did. Before, `finish` proposed creating `README.md` over such a link, and a write through a dangling link creates
  its target, possibly outside the repository. `check` reads no README and is unchanged.
- The finisher never proposes an edit whose path is a symbolic link or lies under one, dangling or not, pointing inside or
  outside the folder. It drops the edit and says why in its notes. A README that is a working link was already left alone;
  that is now also guarded for every edit.

## [0.3.4] - 2026-10-21

### Changed
- Warden is re-pinned from `9d9a71d...` (0.13.2) to the full commit `580f659336818b4a5a2c0ca235d2344012536426` (Warden 0.13.3,
  not tagged). Warden still pins CNS to the same commit as Burnish (`5252cee...`, v1.8.0), so `pip install -e ".[dev]"`
  resolves in a fresh environment with `pip check` clean and without `--no-deps`.
- The drift tests use the same Warden release and commit in their fixture pyproject.
- The `[Unreleased]` link is a compare view (from the commit that set the latest version to the head commit) instead of a
  single-commit URL, and a test keeps it one.
- `main`'s change to `burnish/cns_boundary.py` (the retired composition-engine advice) is merged into this branch.

### Fixed
- `critic`, `inspect`, `readme`, `cns` and `finish` skipped a dangling `.py` symbolic link in a tree that also had real files
  and exited 0, while `check` exited 2. They now exit 2 with the reason "broken symbolic link", as `check` does.
- `readme-critic` on a dangling README link said it "found no README to read". It now exits 2 and says "broken symbolic link".

## [0.3.3] - 2026-10-21

### Changed
- Warden is re-pinned from `ec551d8...` (0.13.1) to the full commit `9d9a71d1bc3195f0abd9aee8fe553cc09838b684` (Warden 0.13.2,
  not tagged). Warden still pins CNS to the same commit as Burnish (`5252cee...`, v1.8.0), so `pip install -e ".[dev]"`
  resolves in a fresh environment with `pip check` clean and without `--no-deps`.
- The drift tests use the same Warden release and commit in their fixture pyproject.

## [0.3.2] - 2026-10-17

### Added
- Tests that every GitHub Action in the workflow is pinned to a full commit with its tag in a comment, that the Rust exemplar's
  `Cargo.lock` is tracked and that the Rust job builds with `--locked`.
- A test that the sample output under Usage in the README is exactly what `burnish readme-critic .` prints for this repository.
- A test that `critic`, `readme`, `inspect`, `cns` and `finish` on Python with no README report or generate the README and
  exit 0 (as the README's exit-code section now says).
- Tests that the changelog says no release is tagged without claiming the older `v0.10.0` tag is current, and that its links
  point at commits.

### Changed
- The Rust exemplar's `Cargo.lock` is committed (it was in `.gitignore`), and CI runs `cargo clippy` and `cargo test` with
  `--locked`, so the Rust job is reproducible.
- `actions/checkout` (v4.2.2) and `actions/setup-python` (v5.6.0) are pinned to full commits in CI.
- The README's critic sample is regenerated from the real command on this repository. The old one was output about another
  repository and listed four failures under a headline that said five.
- The changelog no longer says that no release has been tagged yet without mentioning the older `v0.10.0` tag, and its links
  are compare views between commits instead of the branch.

### Fixed
- `burnish check` on a broken symbolic link with a Python name (for example `.py`) still exits 2 and now says "broken symbolic
  link" instead of the error a read of it happened to raise.

## [0.3.1] - 2026-10-17

### Changed
- Warden is re-pinned from `2cf0eec...` (0.12.0) to the full commit `ec551d8e10f82b6e3e681593a97011ae517d360b` (Warden 0.13.1,
  not tagged). Warden now pins CNS to the same commit as Burnish (`5252cee...`, v1.8.0), so `pip install -e ".[dev]"` resolves
  in a fresh environment with `pip check` clean and without `--no-deps`.
- The drift tests use the same Warden release and commit in their fixture pyproject.

## [0.3.0] - 2026-10-17

### Added
- `burnish check`, `critic`, `readme-critic`, `inspect`, `readme`, `finish` and `cns` now fail closed: a path that does not
  exist, is not a folder, holds nothing to read (no Python files, or for `readme-critic` no README) or has a file that
  cannot be read exits 2 with the reason on stderr. They used to print "0 finding(s)" and exit 0.
- The critics check three kinds of README sentence against the tree (`burnish/drift.py`): a "pinned to tag X" claim against
  the ref and release comment in `pyproject.toml`, a "no other dependencies" claim against the declared dependencies and the
  third-party imports, and a stated test count against a collected count. With no collected count (`--collected N` on
  `critic` and `readme-critic`, or Warden's measured suite) a stated test count is reported as unverifiable.
- `readme-critic` exits 1 on any such contradicted claim, at every tier.
- The test-count reader recognises "N test cases" and "N tests are collected".
- Logging to stderr through the standard library: `--verbose` / `-v`, and `BURNISH_LOG_LEVEL`.
- The exit codes (0, 1, 2) are documented in the README and kept equal to the code by a test.
- `ruff` and `mypy` configuration in `pyproject.toml`, both run as CI gates, and Python 3.13 in the CI matrix and classifiers.
- This changelog, and tests that tie `burnish.__version__`, `--version`, the README status line and the newest changelog
  entry to the version in `pyproject.toml`.

### Changed
- CNS is pinned to a full commit (`5252cee...`, release v1.8.0) instead of the `v1.8.0` tag. Warden is still pinned to the
  full commit `2cf0eec...` (0.12.0, not tagged). The release each commit corresponds to is a comment on its line.
- The README no longer restates the Warden pin or a test count, and says which dependencies there are. The pin tests now
  require a full 40-character commit, not a tag, and check that each pin comment names the release that is installed.
- `burnish critic` exits 1 for a README that states a test count and was given no measurement. Wording the count away, or
  passing `--collected`, restores the old result.

### Fixed
- The `mypy` errors (typing gaps in the package and tests) and the `ruff` F401 (unused import) the audit found. One narrow, commented
  `# type: ignore[arg-type]` remains in a test that passes a bare string on purpose.
- A closed output pipe no longer reports "cannot read a file".

## [0.2.0] - 2026-10-08

### Added
- The one-time finisher (`burnish.finisher:Burnish`) that Warden runs after the loop: whitespace tidy and one generated,
  marked README section that never touches the author's words.
- `burnish finish`, `readme`, `cns`, `inspect`, and the README critic with its three tiers (`readme-critic`).

### Changed
- Renamed from Streamline to Burnish.
- Pinned Warden to a commit, then to successive release tags as Warden moved (v0.8.0 to v0.11.x).

### Fixed
- The finisher is a fixed point and edits only between its own markers; it never proposes a change to tests, CI files or
  fixture folders (specimens, golden files, snapshots, a corpus); README test counts are checked against the measured
  suite, with "mentioned, not checked" for counts that belong to something else.

## [0.1.0] - 2026-10-08

### Added
- The criteria as data, the Python checker (eight rules), the README standard and critic, and reference exemplars in
  Python, Rust and C++23 that read one file of test vectors.

[Unreleased]: https://github.com/wking53214/Burnish/compare/4a31452ca5a6cd6d100821e3eeb1a9862d7fece0...4a31452ca5a6cd6d100821e3eeb1a9862d7fece0
[0.5.32]: https://github.com/wking53214/Burnish/compare/28a7299ecb562d3cc75dcd1d87ef9c6bedd47243...4a31452ca5a6cd6d100821e3eeb1a9862d7fece0
[0.5.31]: https://github.com/wking53214/Burnish/compare/d5add5f2bd663002e73a27ed8b47a35dd6f4ed16...28a7299ecb562d3cc75dcd1d87ef9c6bedd47243
[0.5.30]: https://github.com/wking53214/Burnish/compare/c0e7cb1249cad0e01cb5e02309b2cc2cbadf916c...d5add5f2bd663002e73a27ed8b47a35dd6f4ed16
[0.5.29]: https://github.com/wking53214/Burnish/compare/1275b6bd7a48a907a3bd4e5ce773d6a11ad5b3c3...c0e7cb1249cad0e01cb5e02309b2cc2cbadf916c
[0.5.28]: https://github.com/wking53214/Burnish/compare/16284f03637e694bbfa7227a51ac55c0a861213a...1275b6bd7a48a907a3bd4e5ce773d6a11ad5b3c3
[0.5.27]: https://github.com/wking53214/Burnish/compare/7b37ca51d1e1517246471fd60d1c15f46a3a67d9...16284f03637e694bbfa7227a51ac55c0a861213a
[0.5.26]: https://github.com/wking53214/Burnish/compare/9b23a97e28f958ddb958e4d70969c25f3d8c9c95...7b37ca51d1e1517246471fd60d1c15f46a3a67d9
[0.5.25]: https://github.com/wking53214/Burnish/compare/6301ca2d540e11893f3684f3cc53da0598cd5751...9b23a97e28f958ddb958e4d70969c25f3d8c9c95
[0.5.24]: https://github.com/wking53214/Burnish/compare/1472df76b60ba7f1bf9153988a3623ac3289780a...6301ca2d540e11893f3684f3cc53da0598cd5751
[0.5.23]: https://github.com/wking53214/Burnish/compare/9126988b3c363d4fafb58be0243fb56aea6e53c8...1472df76b60ba7f1bf9153988a3623ac3289780a
[0.5.22]: https://github.com/wking53214/Burnish/compare/353e7b1a41a385255fd83d30e61cee67d5c165e9...9126988b3c363d4fafb58be0243fb56aea6e53c8
[0.5.21]: https://github.com/wking53214/Burnish/compare/ed2d1cd616b973ccf10adb66db92bea55d76243e...353e7b1a41a385255fd83d30e61cee67d5c165e9
[0.5.20]: https://github.com/wking53214/Burnish/compare/ef34aac2ac468133a39a7240099d7724d702de4e...ed2d1cd616b973ccf10adb66db92bea55d76243e
[0.5.19]: https://github.com/wking53214/Burnish/compare/cc73a4fcb5affa8fa5615f7554cabfae6c546447...ef34aac2ac468133a39a7240099d7724d702de4e
[0.5.18]: https://github.com/wking53214/Burnish/compare/6a701d6e42b5473291cdd55b0d08f6df48ccab76...a57d4b615bfd2eb929576eeb5321d4366c1d9a43
[0.5.17]: https://github.com/wking53214/Burnish/compare/6f9d87a76eedd51d0cbc40e393c0de966a2a05cc...a8960d5ceeffa16c1549d4a91487b4e8251bc3e2
[0.5.16]: https://github.com/wking53214/Burnish/compare/791aa65960ed791e577048c03dd6098492865b8d...5261030fa85a523d75d7b9c599441573e464d18c
[0.5.15]: https://github.com/wking53214/Burnish/compare/dc5b577f20696d07361c53555ee8fab508e7ed0f...e4c66cc32e05903c911a29a4cf35e606ba77de14
[0.5.14]: https://github.com/wking53214/Burnish/compare/4761e8b8fdb12c3d74b018fad358d98e918e8ac8...515e9fd69bb0e24fd5f35a71fc1a358283921e60
[0.5.13]: https://github.com/wking53214/Burnish/compare/7e4eb38c32642ceecac7bfe7380bf99118e35bf1...5e67a8e0e373952653ede77ca5549a2bc5df9262
[0.5.12]: https://github.com/wking53214/Burnish/compare/27ea8a6f84fdcda67c0b0a9902c22e3f554e7c3f...a60a0fa3068aebd77161ee0ecdde44bb581dcee2
[0.5.11]: https://github.com/wking53214/Burnish/compare/1b4ef641164bbedb15bc7d9152ea0a63a5793e60...69b9864eda77484a2c762b551822769e6082f2e1
[0.5.10]: https://github.com/wking53214/Burnish/compare/40fb44550cb4c538771f3b9b3e37fe85ffd223f0...f5e62a25cb13d056c94181f6d49d21ceb772169b
[0.5.9]: https://github.com/wking53214/Burnish/compare/8ff2f077a8561bea82504ccd51a49b2747f17252...060e2eb6e2af66ba985d8cf32aa15d5553d31dac
[0.5.8]: https://github.com/wking53214/Burnish/compare/22472e7ec838a1cf9810165963dc1a191fba7df5...522b6b152e8f51bdf9722ece226daf8e39130c90
[0.5.7]: https://github.com/wking53214/Burnish/compare/646978a87f802d0ec1d6fadc29d245c509ca9fba...e5d863f80c70a8a78b7ed5ae96abf1297c056c10
[0.5.6]: https://github.com/wking53214/Burnish/compare/88e74c1e1da80bd6e685b84379e3d90b8500f1fa...1837689d02a18975b43cdcfd2d5143bf0d925f2f
[0.5.5]: https://github.com/wking53214/Burnish/compare/af21c03d4f75f3742d4ab6502242ef16a873831d...3a3b17cc251e54177e37cd2c2dcc0d7248708da0
[0.5.4]: https://github.com/wking53214/Burnish/compare/3f289c84e2e84632ab525ca8e4f232e1509b6d92...a7b0cdc107cb2e53ea0e95ddb89f22f2ebe123a2
[0.5.3]: https://github.com/wking53214/Burnish/compare/472e18c26059d0fe3efe3c92cf3015cd2d0810d0...83b2ae6beac4c89d1d363da4a26d35296a47eb8f
[0.5.2]: https://github.com/wking53214/Burnish/compare/e2f567b971913cff0b764bcdc52b8ec74f10122b...05cf80f9d4fa424528a2a20c3154230475f5eec9
[0.5.1]: https://github.com/wking53214/Burnish/compare/0066cceae67373bc7c0a59228f5f8c1e2154bf49...22101aeace88938f0f857e6c0553b0887fde0d28
[0.5.0]: https://github.com/wking53214/Burnish/compare/d90addf0758e351bd80942ff5413133b170d833a...4a3061498ed0769486aaec07a00668c7bf7edd1c
[0.4.4]: https://github.com/wking53214/Burnish/compare/de326480e94b1b8da8cb8c3b9a9d5806be5db5dc...9fd2d7fc7cb48c76b47c93615008c75636d06bbf
[0.4.3]: https://github.com/wking53214/Burnish/compare/dcb74cc09ff5eb77a029009b0ce5363d79abb890...0940625b32d44f2fde7ddad7f4976127f52d7436
[0.4.2]: https://github.com/wking53214/Burnish/compare/105adf7fd6706a6c5ca1f54f33c2e8bd83664596...245d1f356a28037c7faaa1257287859370a8940c
[0.4.1]: https://github.com/wking53214/Burnish/compare/30b1056e7075ef7cd59eb2911ec92becdf69f43e...6bfb0ba951272740333e2dedb118acaa53a13534
[0.4.0]: https://github.com/wking53214/Burnish/compare/22783b5e2bfa834a6be55f6483865b969cac25e8...265af439334870b9b91d45e7da2996dfe5b386e2
[0.3.29]: https://github.com/wking53214/Burnish/compare/5ca7e2c44ce9dab0058ca94a36ca2b9f2c57c1a3...206c1141ab01907c9d1d577ae8a06bb8a0a60f32
[0.3.28]: https://github.com/wking53214/Burnish/compare/71a7fba13e5f9f4883148644246fca179a28a476...c44c7ac17c9a76318e86d0eddd588d5987438d7b
[0.3.27]: https://github.com/wking53214/Burnish/compare/1d043e10f15a1ffab6ca3d6d443b0513a01b23cc...d7eaa51f66b4407358611a573e017c604abce38f
[0.3.26]: https://github.com/wking53214/Burnish/compare/e75689fba46f1c43e68904eeb814acc6ad279f74...1d043e10f15a1ffab6ca3d6d443b0513a01b23cc
[0.3.25]: https://github.com/wking53214/Burnish/compare/c3b709618ee194cf50179e45456519ad740fe525...e75689fba46f1c43e68904eeb814acc6ad279f74
[0.3.24]: https://github.com/wking53214/Burnish/compare/2c51f6819b2979ff5c40dd257b6f2a30fed0c70f...c3b709618ee194cf50179e45456519ad740fe525
[0.3.23]: https://github.com/wking53214/Burnish/compare/7746906fe81825e8115904ca3b782abadf52b8c2...2c51f6819b2979ff5c40dd257b6f2a30fed0c70f
[0.3.22]: https://github.com/wking53214/Burnish/compare/fda97a67671c9eddff07b0da603b6beb0ab05656...7746906fe81825e8115904ca3b782abadf52b8c2
[0.3.21]: https://github.com/wking53214/Burnish/compare/a01caaa833fa7e9b2f879bf34dd85cbdcd1e14c7...fda97a67671c9eddff07b0da603b6beb0ab05656
[0.3.20]: https://github.com/wking53214/Burnish/compare/182b42df5e709f5de9521ce1aa907aaf35a71b44...7c7e5501cc804f2f33fcacdf9a3d5af6ec4cebbe
[0.3.19]: https://github.com/wking53214/Burnish/compare/e0070738dd918d7ddc0427ace385a81c3e7ee57e...3d190985eded48d8e75ea8d62c1ccd0b8fc8feab
[0.3.18]: https://github.com/wking53214/Burnish/compare/ad22ca1af36c41fa99093061317c987f9990d1a5...1b2ae39f63974331338d08e1c8d767fd9c81f661
[0.3.17]: https://github.com/wking53214/Burnish/compare/ea107c72a7e54bcbfc73e7ebe0f7680ac951db00...ad22ca1af36c41fa99093061317c987f9990d1a5
[0.3.16]: https://github.com/wking53214/Burnish/compare/ce243bb3c93309dbdc82d016224d77c9b121821d...ea107c72a7e54bcbfc73e7ebe0f7680ac951db00
[0.3.15]: https://github.com/wking53214/Burnish/compare/09b5a787393ee5c9dd27e1545aa0bb38faf924ff...ce243bb3c93309dbdc82d016224d77c9b121821d
[0.3.14]: https://github.com/wking53214/Burnish/compare/118785b14f9b01a64d3d92fef63eb06efa5062d7...09b5a787393ee5c9dd27e1545aa0bb38faf924ff
[0.3.13]: https://github.com/wking53214/Burnish/compare/2a96c353a5e99de55a99cf6a81d182e7b9afcd78...e9477b85612b48f453be07046d0dd7e63afa86a0
[0.3.12]: https://github.com/wking53214/Burnish/compare/fc9599d2c01fc21aa77626cb8a4f2b2b0b0f77a8...439c4f54ced319512b44ceff5e8a09b650c06ed5
[0.3.11]: https://github.com/wking53214/Burnish/compare/cd09fb49567f9fcf053999233c6ad64da9c6ebe0...801ef9b2897cf35dec94a0c17387a13ad4beccc1
[0.3.10]: https://github.com/wking53214/Burnish/compare/61823a9423a7193e726f5d792f0af50429576474...42d6130df7b8f157e05f0de5dc3c9d9663f2d9aa
[0.3.9]: https://github.com/wking53214/Burnish/compare/9e37d33dd64239ab0702dd23a85afe1add3f4597...815cc0353236f3def816a4ada9434299c1a402e8
[0.3.8]: https://github.com/wking53214/Burnish/compare/befc4291b07c48a18a5bdfddec803144b58f9043...2f1d3eb8dab98050966e33c842e843c6ec70c4b1
[0.3.7]: https://github.com/wking53214/Burnish/compare/2244d9cb6ce2ce1e48f38ff59f7386ef2d194897...a625ec266d214177651acc08122452b3612a559c
[0.3.6]: https://github.com/wking53214/Burnish/compare/72f0681756b14ffaf88249472fb840775c93df75...201c0e660cb9ccbddafbea8af25216d8dc28fb5a
[0.3.5]: https://github.com/wking53214/Burnish/compare/077ce13b93773bbb68bd085b0b33d5b5cb1042f2...5692b33092a79a33b52d08ca7949aa662895ee97
[0.3.4]: https://github.com/wking53214/Burnish/compare/057f3ee90f8c24419cd690f1fcd72c1c886922e6...5a054841b466c7faeb2d3649383f8db9fc74d656
[0.3.3]: https://github.com/wking53214/Burnish/compare/1a3489170a6844a20f41dd92f819026350ccc0f6...ca4235963e022c1df476b7a737de12f05641d945
[0.3.2]: https://github.com/wking53214/Burnish/compare/34a8c8b6fb72a83f531b6d3f7806f996b6fa6316...d708bc83c86206f21ff9735b8fbe82c105b0008c
[0.3.1]: https://github.com/wking53214/Burnish/compare/26b6bda96d849e6d2045cd4f724ed1bb4845d799...34a8c8b6fb72a83f531b6d3f7806f996b6fa6316
[0.3.0]: https://github.com/wking53214/Burnish/compare/7d3a8ead654c45fa5d8fec48fee8dba25e4cb926...26b6bda96d849e6d2045cd4f724ed1bb4845d799
[0.2.0]: https://github.com/wking53214/Burnish/compare/420156d1ec8a3dd98a55f356265370ecb0bcc4c7...7d3a8ead654c45fa5d8fec48fee8dba25e4cb926
[0.1.0]: https://github.com/wking53214/Burnish/commit/420156d1ec8a3dd98a55f356265370ecb0bcc4c7
