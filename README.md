# Burnish

*Formerly Streamline. Renamed in October 2026; the role is unchanged.*

What makes code beautiful, written down, checked, and applied to itself.

[![CI](https://github.com/wking53214/Burnish/actions/workflows/ci.yml/badge.svg)](https://github.com/wking53214/Burnish/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)

[Install](#install) | [Usage](#usage) | [What works](#what-works-and-what-shows-it) | [What does not](#what-does-not-work-or-is-not-proven) | [Known defects](#known-defects-open) | [Architecture](#architecture) | [Languages](#languages) | [FAQ](#faq) | [Design](docs/DESIGN.md) | [Criteria](docs/CRITERIA.md) | [README standard](docs/README_STANDARD.md)

**Status:** version 0.5.26, alpha, maintained by one person. The Python checker, the README critic, the claims critic and the finisher are tested (see [What works](#what-works-and-what-shows-it)). The finisher tidies trailing whitespace and keeps one generated, clearly marked facts section in the README. The rewrites for names, comments and guards are designed and **not built**; see [What does not work](#what-does-not-work-or-is-not-proven).

## What this is

Burnish is a Python checker with written standards for Rust and C++23. It is a written set of rules for what makes Python, Rust and C++23 code and a README better, plus the tools that measure a tree against the rules a program can judge: eight Python checks, a README critic with a rule list, and a critic that compares what a README says with what the tree contains. For Rust and C++23 it checks nothing: their rules are written down, and each has one small exemplar that the language's own tools build in CI (see [Languages](#languages)). It can also act as the finisher in the Warden loop (an explicit `--finisher`; it is released from the circuit, see the status note below): it runs once, after the loop has converged, and proposes a whitespace tidy and one generated section in the README. It never writes a file itself; it returns a proposal, and [Warden](https://github.com/wking53214/Warden) applies it or puts everything back.

**Status: released from the circuit (2026-10-29).** Burnish was the finisher seat in the Horsemen circuit, and the owner has released it from the circuit. Released means removed from the circuit and nothing else: the code, the tests, the history and the CI are intact, and Burnish still works on its own as described below. The reason, with the evidence: across the thirteen self-hosting runs of 2026-10-22 and 2026-10-23, the sections the finisher generated were the only change the circuit kept, and the two FINISH_REJECTED results the finisher's change caused (SWIZZLE and JUDGE, first run) were caused by that text. The record is in the CNS repository under `docs/evidence/selfhosting-records-2026-10-23/`. What remains usable on its own: `burnish check`, `burnish critic` and `burnish readme-critic` run standalone on any tree. Standalone here means outside the circuit, and since 0.5.0 also without Warden: every command but `finish` runs with only Burnish and CNS installed (`tests/test_without_warden.py::test_a_standalone_command_runs_without_warden`), and `finish` without Warden exits 2 and names the `finisher` extra, as Install says. (On 2026-11-18, before 0.5.0, every command stopped with `No module named 'warden'` when Warden was missing.) In the circuit, the pinned manifest in the CNS repository omits Burnish, so the circuit does not install it. The explicit flow `--finisher burnish.finisher:Burnish` with a bare `--stack` still works, and a bare `--stack` still needs all six checkouts (drafter and burnish included); only a pinned `--stack-manifest` that omits Burnish, with a folder that lacks it, runs without it. Burnish is free to be reborn elsewhere; that is the owner's intent, not a plan or a promise.

## Role within ≡TACK

- **What it is.** A Python checker with written code standards for Rust and C++23 and a README standard, plus tools that judge a tree against the rules a program can judge: a Python checker, a README critic, a claims critic and a finisher.
- **Authority matrix.** Evaluation (the checkers and critics) and a proposal step (the finisher proposes tidying edits and never writes them itself). It does not define ≡TACK policy, enforce, authorize, authenticate, or keep durable evidence. It is released from the circuit (see the status note under What this is), so nothing in the circuit depends on it.
- **Does not own.** Whether a change is accepted (Warden and the Judge), the answer key, or the human grant.
- **Depends on.** CNS (pinned by release tag). Only the finisher needs Warden, as the `finisher` extra (pinned by full commit); see Install.
- **Depended on by.** No repository runs Burnish as part of its own code: in the ≡TACK checkouts read on 2026-12-10, the only import of it outside this repository is an archived self-hosting repro script in CNS's `docs/evidence/`. CNS tracks Burnish: `cns_composition/consumers.py` lists the CNS shapes Burnish imports, and `contracts/released-seats.json` pins a Burnish commit (both on CNS `main`, read 2026-12-10).
- **Fail behavior.** Commands fail closed: a missing or unreadable path exits 2 with a reason, and a report nobody received is not a success. Weaker spots are under Known defects, for example the critics find claims by phrasing and the test-count check misses some wordy counts.

EXECUTED 2026-11-18 at `1943a12` (`main`), Python 3.13, in a fresh environment after `pip install -e ".[dev]"`: `pytest` gave 663 passed, 0 failed, none skipped, once with this README and once with the README as it was before this section was added. That count is from 2026-11-18 and is out of date: the suite has grown, and a run at `0a27f72` on 2026-12-09 gave 1570 passed, 0 failed, none skipped. `ruff check .`, `mypy`, `burnish check .`, `burnish critic .` and `burnish readme-critic . --tier over-the-top` each exit 0. The same count was recorded on 2026-11-15 at `6326fb1`, when only the four document-checking test files were re-run after the edit. Not run: CI on GitHub, Python 3.11 and 3.12, the Rust and C++ jobs.

## Why it exists

On 2026-10-08 the critic, the narrative reader and the README compiler were removed from Warden's package (Warden commit `81cd431`, when Warden was still called Elegant), so that Warden would only govern change and the opinion about what better code is would live in its own repository. This repository started the same day under the name Streamline. The opinion could then be judged, improved and applied to itself.

## Install

```bash
pip install git+https://github.com/wking53214/Burnish.git   # installs main, which is 0.5.26 (set 2026-12-01)
```

This also installs [CNS](https://github.com/wking53214/CNS), the shared data shapes Burnish reads and writes, pinned in
`pyproject.toml` (see `dependencies` there). That is all `check`, `critic`, `readme-critic`, `inspect`, `readme`, `cns`,
`criteria` and `languages` need. Python 3.11 or newer; CI runs 3.11, 3.12 and 3.13 on Linux, Windows and macOS.

Only `burnish finish` needs [Warden](https://github.com/wking53214/Warden), which the finisher plugs into. Warden runs on
Linux and macOS, not on Windows, so `finish` does not run on Windows. Install it
with the `finisher` extra, which pins Warden to one commit (see [Bumping the Warden pin](#bumping-the-warden-pin)):

```bash
pip install "burnish[finisher] @ git+https://github.com/wking53214/Burnish.git"
```

Without it, `burnish finish` says Warden is missing and exits 2; every other command runs as usual. If you install Warden
separately, use the commit `pyproject.toml` names.

Do not install any of these by bare name. Burnish is not on PyPI (on 2026-10-22 there was no project of that name there), and `warden` and `cns` on PyPI are other people's projects. Use the git URL above or a checkout.

To work on it:

```bash
git clone https://github.com/wking53214/Burnish.git
cd Burnish
pip install -e ".[dev]"
pytest
ruff check .
mypy
```

CNS has a migration note. The pin moved from `v1.9.0` to `v2.0.0` in Burnish 0.3.11. Burnish imports `cns.seat`, `cns.suite`, `cns.epistemic` and `cns.defect`, and its suite passes against the installed 2.0.0 with no change to Burnish's source code. The pin then moved from `v2.0.0` to `v2.1.0` in Burnish 0.3.15, together with the Warden pin, again with no change to Burnish's source code, and from `v2.1.0` to `v2.2.0` in Burnish 0.3.16 (a lightweight tag, so the tag is the commit named in the comment; the `cns` package at v2.2.0 equals v2.1.0 except its version string), together with the Warden pin once more and again with no change to Burnish's source code.

### Bumping the Warden pin

The `finisher` extra depends on one exact Warden commit (see `[project.optional-dependencies]` in `pyproject.toml`), so
a change on Warden's `main` cannot break it without anyone noticing. To move to a newer Warden:

1. Pick the Warden commit you want, and note the release it belongs to.
2. Put the full 40-character commit after the `@` in the `warden @ git+...` line of `pyproject.toml`, and the release it
   corresponds to in the comment on that line. The CNS line is different: it is pinned by its release tag
   (`@v4.4.0`), the spelling every repository in the circuit uses, with the commit the tag is in the comment.
3. Run `pip install -e ".[dev]"` and `pytest`. The tests check that Warden is pinned to a full commit, that CNS is
   pinned by tag, and that this package's `requires_contract` matches the installed Warden's `CONTRACT`.
4. Open a pull request. CI runs the same checks.

### Bumping the toolchain pins

The Rust and C++23 jobs are pinned so that a new stable release cannot turn CI red without anyone choosing it:

- **Rust.** `exemplars/rust/rust-toolchain.toml` names one exact release (`channel = "1.99.0"`, with clippy and rustfmt).
  The job installs it, prints `rustc`, `cargo` and `clippy` versions, and fails if `rustc` is not that release. To move,
  change `channel`, then run `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings` and
  `cargo test --locked` in `exemplars/rust`, fix any new lint the release brings, and open a pull request.
  `rust-version` in `exemplars/rust/Cargo.toml` is the declared minimum the crate says it supports; CI does not build with
  it, so it is not claimed to be tested. Keep it at or below `channel`.
- **C++23.** The job runs on the named image `ubuntu-24.04`, uses the `g++-${GXX_MAJOR}` and `cmake` the image ships (installing them from apt only if one is missing), prints
  both versions, and fails unless the g++ major version is `GXX_MAJOR` and the cmake major version is `CMAKE_MAJOR`
  (both set in the job's `env:` in `.github/workflows/ci.yml`). Exact apt package versions are not pinned because the
  archive drops old ones. The cmake release is whatever the image provides (CI runs have seen both 3.28.3 and 3.31.6),
  so only its major version is asserted; the warnings come from g++. To move to another compiler, change `GXX_MAJOR`
  together with the image, then run the three `cmake` and `ctest` steps from that job.
- **Runner image.** Moving either job to a newer Ubuntu image is a bump of the same kind: change `runs-on`, then the values above.

## Usage

Ask for a blunt review of any repository's README:

```bash
burnish readme-critic path/to/repo
```

```text
# README critic: README.md

Over the top. Every rule holds. Re-run it after every change; it will not stay that way by itself.

## What holds
- RM-TITLE Title
- RM-ONELINER One-line description
- RM-INSTALL Install, with a command
- RM-USAGE Usage, with a code block
- RM-LICENSE License, named
- RM-LINKS No broken relative links
- RM-SIZE Under GitHub's size limit
- RM-CONTRIB Contributing, with a stance
- RM-LIMITS Says what it will not do
- RM-STATUS Project status
- RM-SUPPORT Where to get help
- RM-TOC Navigation for a long README
- RM-FENCES Code blocks name their language
- RM-EXAMPLES Runnable examples
- OT-QUICKLINKS A way in within one screen
- OT-VISUAL A picture of the thing
- OT-DEMO A demo with its output
- OT-BADGES Badges that carry information
- OT-ARCH Architecture with invariants
- OT-EVIDENCE Claims come with their evidence
- OT-FAQ A FAQ
- OT-ALTERNATIVES Compared with the alternatives
- OT-ROADMAP A roadmap
- OT-DECISIONS Design decisions linked
```

That output is real: it is what `burnish readme-critic .` prints for this repository's own README, and a test fails
if this block stops matching the command. A README with gaps gets a failures section instead, one line per broken rule.
The exit code is 1 when the README is below the tier
asked for (`--tier minimum`, `strong` or `over-the-top`), or when it states a pin, a dependency list or a test count
that the tree contradicts or cannot back.

Check Python code against the rules a program can judge:

```bash
burnish check path/to/repo
```

```text
risky.py:4: PY-TYPE: `risky` has no annotation for: path, return
risky.py:8: PY-EXC: bare `except:` catches everything, including KeyboardInterrupt; name the exceptions
risky.py:8: PY-SWALLOW: the handler only passes, so a failure looks like success; handle it or let it rise
burnish check: 3 finding(s) (PY-EXC 1, PY-SWALLOW 1, PY-TYPE 1)
```

That output is also real, from a four-line demo file with a bare `except` that
passes. The exit code is 1 when anything is found.

The other commands:

| Command | What it does |
|---------|--------------|
| `burnish critic PATH` | Checks claims in the README and PROVENANCE against what the tree contains: test counts, pins, dependency lists. Ends with one outcome: PASS (exit 0), FAIL when evidence contradicts a claim or the tree breaks a rule (exit 1), or INCOMPLETE when nothing is contradicted but a claim could not be checked, for example an unmeasured test count (exit 4) |
| `burnish inspect PATH` | What the tree declares about itself, as JSON |
| `burnish readme PATH` | Prints a README draft compiled from the tree. Never writes |
| `burnish finish PATH` | Lists the files the finishing proposal would change. Never writes |
| `burnish cns PATH` | A recommendation about a repository's CNS seam, decided from its imports and `pyproject.toml`, with the evidence it rests on. Never modifies CNS |
| `burnish criteria` | Every criterion, its level, and how implemented it is |
| `burnish languages` | What is written down and what is enforced, per language |

The README critic has its own command, `burnish readme-critic PATH [--tier minimum|strong|over-the-top]`, shown above.

### What the critics catch that a reader would

Four kinds of sentence are checked against the tree, not just against the README's own shape:

- **A pin.** "Pinned to tag X" is compared with the ref and the release comment on that dependency's line in
  `pyproject.toml`. The README should point at `pyproject.toml` rather than restate the pin.
- **A dependency list.** "No other dependencies" is compared with the dependencies declared there and the third-party
  modules the code imports.
- **Optional dependencies.** Pins and dependencies in `[project.optional-dependencies]` and `[dependency-groups]` are read
  too. A claim that only an extra backs is not called false: the critic lists it as supported and says it holds for the
  optional dependency only. A module imported behind a `try` that expects the import to fail, or under `TYPE_CHECKING`,
  counts as optional. A module imported inside a function does not: if pyproject.toml declares it nowhere, a claim that nothing else is
  needed is reported as not confirmed. A claim said twice in two phrasings is reported once.
- **A broken `pyproject.toml`.** One that is there but is not valid TOML (or not UTF-8) backs nothing. A pin or dependency
  claim is reported once per kind as not checked and counts as unsupported, the critic lists the problem under UNKNOWN,
  and `inspect` gives it as `metadata_problem`, because the name and version it shows were then read line by line. The
  critic ends INCOMPLETE on such a tree even when the README makes no pin or dependency claim, and FAIL only if
  something else is contradicted.
- **No `pyproject.toml` at all.** A pin or dependency claim then has nothing to be checked against, so it is reported
  once per kind as not checked and the critic ends INCOMPLETE. A tree with no such claim is not affected.
- **What the program needs.** A sentence saying the program needs a package ("every command imports Warden and stops
  without it") or runs without one ("the tool runs without requests installed") is compared with what the entry points
  in `[project.scripts]` load at start, following the project's own imports. A route behind a `try` that expects the
  import to fail counts as optional, unless the `try`'s handler stops the program (raise, `sys.exit`, `exit`, `quit`);
  then the import counts as loaded at start, or as inside a function if it is in one. The claim is called false only on a complete reading: every module on the way
  parsed, no import by name, and no unguarded import inside a function; otherwise it is reported as not settled. A
  sentence about one part, with nothing said about the rest, or whose subject is only "it", is listed under "Identified,
  not checked" and changes no outcome. History, rules, wishes and quotations are not read as claims.
- **Python version claims.** A sentence or badge that says the program works on, is tested on,
  or does not support named Python versions is compared with `requires-python`, the Python classifiers and the CI matrix
  in `.github/workflows`. "3.11 or newer" states a minimum. Only `requires-python`, which pip enforces, can make a claim
  false: "works on Python 3.9 or newer" is contradicted when pip refuses 3.9, and so is "3.11+" when pip refuses 3.13. The
  classifiers and CI can only back a claim; a version they do not list leaves it not settled. A denial ("Python 2 is not
  supported") and a "tested on" claim are never called false. pip enforcing a range does not show the program works on
  each version, and every verdict says so.
- **Platform claims.** A sentence that says the whole program runs on, is tested on, or does not run on Linux, macOS or
  Windows is compared with the Operating System classifiers in `pyproject.toml` and the runners of every CI job in
  `.github/workflows` that runs the project (an install of it, pytest, tox or nox), read through matrix values, include
  and exclude. They can only back a claim; a system they do not list leaves it not settled, and "tested on" is backed by
  CI only. A denial ("Windows is not supported") is never called false on its own. One thing makes a platform claim
  false: the README saying both that the program runs on a system and that it does not. Then both sentences are
  contradicted, each names the other's line, and neither verdict says which one is wrong. A sentence about another
  subject ("Warden runs on Linux", "the `finish` command does not run on Windows", "CI runs ..." is a tested claim, not
  this one) or only a pronoun is not read as a claim about the program.
- **Dependency version claims.** A sentence that pins a package ("Pinned to requests==2.31.0", or the package named first) or gives a floor ("Requires requests 2.31 or newer", "Needs requests>=2.31") is compared with what
  `pyproject.toml` declares for that package. It can be backed by a declared pin or floor that matches. It is false
  only when the declared range rules the README out, because pip would refuse that version: a pin the range excludes,
  or a floor above every version the range allows. A range that merely allows the version, a package declared only as
  an optional dependency, a requirement with an environment marker and a package the code imports but
  `pyproject.toml` does not declare leave the claim not settled. A package nothing shows is not judged at all ("Requires
  git 2.30" may be a system tool); its sentence stays on the census. A sentence naming a package that has a pin of its
  own in `pyproject.toml` ("Pinned to requests 2.31.0") is no longer taken for a git pin. Requirements files, lock
  files and system packages are not read, and every verdict says so.
- **A test count.** Burnish counts no tests, so a number the README gives for its suite is reported as unverifiable
  unless a count is supplied: `--collected N` takes the total from `pytest --collect-only -q`, and when the
  finisher runs under Warden the measured suite is used instead. A count that cannot be true is reported either way.
  A collected count is a count, not a result: "240 tests pass" with 240 or more collected is still unverifiable, since
  nobody measured whether they pass, and the critic ends INCOMPLETE.
  A ceiling on the suite's size ("under 5 tests", "at most 5 tests") is broken only by a collected count above it, with
  the edge exact ("under 5" breaks at 5, "at most 5" at 6). An approximate count ("about 20 tests") has no edge to test
  and is never judged; it is counted with the mentions that belong to something else. A ceiling on something other than
  the suite ("up to 5 tests run in parallel") is not read as a claim about the suite.
  The simplest honest README states no such number.

Every finding in the `burnish critic` report says where it comes from, so a reviewer can repeat it without trusting
Burnish's reading. Under each row are six lines: the claim and the line of the README (or other file) that states it; the
evidence, as a file and line (or, for a suite result or a `--collected` count, what was handed in); the method used; whether
the evidence is direct (it states the fact), inferred (a reading another person could make differently, such as which
package a module belongs to) or none (nothing could be had); what was not inspected; and the reason for the verdict. A
line number is the file's own, counted after any generated section and with any line ends. A file that does not parse and
a `pyproject.toml` that cannot be read are rows of their own, with the line the parser stopped at. These six lines are
printed in the report only; the generated README section is unchanged. A seventh line gives the verdict state:
EVIDENCE_SUPPORTS, EVIDENCE_CONTRADICTS (the only one that makes the critic FAIL), EVIDENCE_INSUFFICIENT or NOT_CHECKED,
with the trail through CLAIM_IDENTIFIED and EVIDENCE_FOUND that led to it. A contradiction always rests on evidence that
was read; a claim with no evidence is never called false.

After the rows, a section headed "Claim-like, not read" lists each README sentence that sounds like a claim about the
Python version, the platforms, speed, security, compatibility, finished features, building or deploying, or coverage, and
that no check read, with its line. The list is found by word lists, not by understanding, and it changes no outcome: a
README can still PASS with sentences in it. It is there so that a sentence no check reads is visible rather than silent,
which is how the Warden sentence fixed in 0.5.13 got through.

### Exit codes and logging

Every command that takes a path reads a folder, and a folder it cannot read has no verdict: a missing path, a path
that is not a folder, a folder with nothing to read (no Python files, or for `readme-critic` no README) and an
unreadable file all exit 2 with the reason on stderr, never "0 findings". `critic` compares the README with the code, so a
folder that holds a README and no Python files also exits 2 ("nothing to check"): a verdict that the story is consistent
with nothing would be empty. `readme-critic` reads a README on its own, and `inspect`, `readme`, `cns` and `finish` still
accept one. A broken symbolic link with a Python name (`.py`) is an unreadable file, and every command that reads Python
says "broken symbolic link" for it. So is a broken link with a README name, for every command that reads or may write the
README (all but `check`), instead of "found no README": a write through it would create its target, wherever that is. `finish` also never proposes an edit to a file that is a symbolic link or lies under one, whether the
link is broken or not; it says so in its notes.
`check` walks the tree the way every other command does, with one list of skipped folders (`burnish/files.py`): vendored,
generated, fixture, environment and build folders are not read. It does not follow a symbolic link to a directory (nor does any other command): Python files that can
only be reached through one are not read, nor is a `.py` file that is itself a link, and nothing is printed about them. A tree whose only Python is behind such a link has nothing to check and exits 2.

A folder with Python but no README is not a failure for `critic`, `readme`, `inspect`, `cns` or `finish`; only
`readme-critic` needs a README to judge. The missing README is itself reported or supplied: `critic` lists "There is no
README" among what is still ugly, `inspect` says `readme_exists` is false, `readme` prints a compiled draft, and `finish` lists
`README.md` as a file it would create. Each exits 0, and a test keeps that so.

| Code | Meaning |
|------|---------|
| 0 | Nothing to report at the level asked for. |
| 1 | Findings, or a README below the requested tier, or a README claim the tree contradicts. |
| 2 | Could not run: bad usage, a path that is missing or unreadable, a path with nothing to check, or `finish` without Warden installed. |
| 3 | The report could not be delivered (standard output closed or full) and the check itself would have exited 0. |
| 4 | `critic` only: nothing is contradicted, but evidence some claim needs could not be had (outcome INCOMPLETE). |

A report that cannot be delivered is not a silent success. If the reader of a pipe went away (`burnish critic . | head -3`),
the output is cut short, one line on stderr says so, and the exit code stays the one the check earned: the reader chose to stop,
and the check still ran to the end. Any other failure to write standard output (it is closed, or the device is full) also gets
one line on stderr saying why. An earned 1 or 2 stays as it is; an earned 0 becomes 3, because exit 0 would claim a report
that nobody received. No command ends in a traceback for this, including `--version` and `--help`, and the exit status 120
that Python gives a failed flush at exit is never what you see. The line goes to stderr; if stderr cannot be written either,
the exit code is all there is.

Messages go to stderr through Python's `logging`. `--verbose` (or `-v`, before or after the command) shows the debug trail,
and `BURNISH_LOG_LEVEL` (`DEBUG`, `INFO`, `WARNING`, `ERROR` or `CRITICAL`) sets the level when `--verbose` is not given.
A test keeps this table equal to the code.

This is the standalone, explicit flow, not part of the circuit: to finish a repository, hand Burnish to Warden as the finisher. Nothing
is written without `--authorize`:

```bash
warden tagteam path/to/repo --drafter drafter.seat:Drafter --finisher burnish.finisher:Burnish --ghost-root ../ghost_tools --swizzle-root ../SWIZZLE
```

That command needs a change to govern (a Drafter installed, or the claim seat with `--claim-commit` or `--claim-diff`, which made the Drafter optional) and checkouts of Ghost Tools and SWIZZLE beside the target, and it is a sketch of the shape: the flags exist in the pinned Warden's `warden tagteam --help`, but no test in this repository runs this exact command. Run with `--finisher burnish.finisher:Burnish` and no Drafter, Warden only observes and ends `INCONCLUSIVE` (exit 6) with nothing proposed; that was seen once by hand on 2026-10-22 and no test holds it.

### What the finisher does to a README

It writes only between two comment lines of its own, which Markdown does not
show. Everything else in the README is yours and is never touched, even a
section you headed "Claims vs reality".

```text
<!-- burnish:begin claims-vs-reality -->
## Measured facts (generated)
...
<!-- burnish:end -->
```

Inside that section it says what Warden measured, what was not measured, and
where a number you wrote does not match (for example "The README says a count of
999; the measured suite does not match it. These disagree."). It writes no number of
its own that goes stale: no count of passed tests, no count of Ghost findings or change cycles, no pin and no
version. It says whether the suite was green, which kinds of finding Ghost still reports and which checks never ran, so a
repository whose own tests forbid a hard-coded count in its README can keep the section. It judges only claims
about this project's own suite ("all tests pass", "30/30 passing", a bare
full-coverage figure). It does not judge a change ("added 5 tests"), a history ("before the
fix, 10 tests failed"), another thing's count (a version, a file, a table row, a
named subject) or a denial ("we make no claim of full coverage"). Counts it skips
because they belong to something else are only counted, never quoted, so Ghost
Tools does not read the report as a new claim. Skipped tests are not failures: a
claim of 30 passing over 28 passed and 2 skipped agrees, with the skips noted,
unless the README says nothing is skipped. It reports; it never rewrites your
sentences. Run it again on its own result and it proposes nothing. A
reStructuredText or plain-text README is not changed at all; Burnish only says
so in its notes. If a repository has no README, it writes a README.md once.

Markers shown in a fenced or indented code block, or inside an HTML comment, are
examples and are ignored. Everything you wrote is kept byte for byte, including
trailing blank lines, mixed line endings and a missing final newline; the block
is added after it. A README that ends inside an HTML comment that was never
closed gets a closing `-->` line first, so the block is not swallowed.

### What the finisher will not touch, and when it tidies code

It never proposes a change to a test file, test setting, CI file or Ghost file
(`test_*.py`, `*_test.py`, `tests/`, `testing/`, `conftest.py`, `noxfile.py`,
`tox.ini`, `pytest.ini`, `setup.cfg`, `pyproject.toml`, `.github/`, `.ghost_*`):
the Judge turns away a run that changes one, even by whitespace, and Warden then
puts everything back. It also skips vendored and generated code, using the same
list Warden uses: `vendor`, `third_party`, `extern`, `external`, `generated`,
`gen`, `build`, `dist`, `node_modules`, and any file whose first ten lines say
"do not edit", "generated by", "auto-generated", "autogenerated" or
"@generated". The list is copied from Warden's guard, not imported, so a change
there needs a change in `burnish/files.py`.

A finish that mixes code with the README is rejected whole under Warden's
default `documentation` grant. Burnish cannot see the grant itself, so by default it
proposes only the README. Warden (0.11.0 or newer) sets Burnish's `scope` to the
grant's scope before the finish, so a run with `--scope code` gets the tidied
Python files too. Outside Warden, say it yourself: `BURNISH_SCOPE=code`,
`Burnish(scope="code")` or `burnish finish PATH --scope code`. After a finish,
`docs_edits` and `code_edits` hold the two kinds of edit, and `finish_docs` and
`finish_code` return one proposal each.

## What works, and what shows it

Each line names the test, the CI job (`.github/workflows/ci.yml`: `python` on 3.11, 3.12 and 3.13, `rust`, `cpp23`) or the command that shows it. A line with no such pointer would be cut. The tests run against the Warden commit and the CNS tag that `pyproject.toml` names; for this release the suite ran on 3.11, 3.12 and 3.13 with nothing skipped on Linux; on macOS some tests are skipped, and on Windows some are skipped and the tests that need Warden are left out (CI run 48418618468 on `16284f0`).

- **The Python checker finds eight things.** The checks are `PY-EXC`, `PY-SWALLOW`, `PY-STAR`, `PY-DOC`, `PY-NAME`, `PY-CMP`, `PY-RET` and `PY-TYPE`. `tests/test_checks.py` has a test for each, for example `tests/test_checks.py::test_bare_except_is_found`. A file it cannot parse is a finding, not silence (`tests/test_checks.py::test_unparseable_file_is_reported_not_skipped`).
- **Burnish passes its own checks.** `tests/test_self.py::test_burnish_passes_its_own_python_checks` and `tests/test_self.py::test_burnishes_readme_is_over_the_top_by_its_own_critic`. CI runs `burnish check .`, `burnish critic .` and `burnish readme-critic . --tier over-the-top` in the `python` job.
- **The README critic judges a README against its rules and gives no score.** `tests/test_readme_critic.py`. The sample under Usage is held to the real output by `tests/test_docs_in_sync.py::test_the_readme_sample_is_what_the_readme_critic_says_about_this_repository`.
- **The claims critic compares a README's pin, dependency list and test count with the tree.** `tests/test_drift.py`. Each finding names its claim, evidence, method, basis, what was not inspected and its reason, and each line it names holds what it says: `tests/test_provenance.py::test_every_row_has_all_six_fields_and_the_report_prints_them`. Burnish's own README is held to it by `tests/test_self.py::test_burnishes_readme_makes_no_claim_its_tree_contradicts`.
- **Commands fail closed.** A missing path, a path that is not a folder, a folder with nothing to read and an unreadable file exit 2 and say why (`tests/test_cli_fail_closed.py::test_a_path_that_does_not_exist_exits_2_and_says_so`). A broken symbolic link is named as one (`tests/test_cli_fail_closed.py::test_a_broken_py_symlink_among_real_files_makes_every_command_exit_2`).
- **A report nobody received is not a success.** `tests/test_cli_delivery.py` runs each printing command in a real process against a closed pipe, a closed descriptor and a full device, with Python's output buffered and unbuffered (`tests/test_cli_delivery.py::test_a_closed_pipe_is_not_a_traceback_and_keeps_the_earned_code`). The exit-code table above equals the code: `tests/test_cli_ops.py::test_the_readme_exit_code_table_matches_the_code`.
- **The read-only commands leave the tree as it was and write nowhere.** Every command but `finish` runs on every planted repository, every CNS example tree and one tree with a bit of everything, under a before-and-after record of the tree and an audit hook that blocks any write on the machine: `tests/test_read_only.py::test_every_read_only_command_leaves_the_tree_exactly_as_it_was_and_writes_nowhere`. Planted writes show the checks catch them: `tests/test_read_only.py::test_the_photo_alone_catches_each_kind_of_change_inside_the_tree` and `tests/test_read_only.py::test_the_tripwire_alone_blocks_each_kind_of_change_inside_the_tree`.
- **The finisher writes nothing.** The `finish` preview and every call Warden makes (`finish`, `finish_docs`, `finish_code`, in both scopes) run on every planted repository, every CNS example tree and two trees with a bit of everything, under the same before-and-after record and write-blocking audit hook as the read-only commands: `tests/test_finisher_write_safety.py::test_the_finish_preview_leaves_every_tree_exactly_as_it_was_and_writes_nowhere` and `tests/test_finisher_write_safety.py::test_every_call_warden_makes_leaves_every_tree_exactly_as_it_was_and_writes_nowhere`. A real child process with its own audit hook runs every call: `tests/test_finisher_write_safety.py::test_as_a_real_process_the_finisher_writes_nothing_anywhere`. Twenty-three planted ways to write, inside the tree and outside it, are blocked: `tests/test_finisher_write_safety.py::test_the_tripwire_blocks_a_finisher_that_writes`. A source search finds no call that writes, renames, removes or makes a file, or starts a program: `tests/test_finisher_write_safety.py::test_the_package_has_no_call_that_writes_files_by_any_python_mechanism`.
- **A finishing proposal cannot silently overwrite a later change.** An edit to a file that exists replaces the file's whole text as it was read, and Warden applies that only if the text is still there. A file edited or deleted after the proposal is refused, and through the real Warden the whole finish is put back: `tests/test_finisher_write_safety.py::test_a_file_changed_after_the_proposal_is_refused_by_warden_not_overwritten`, `tests/test_finisher_write_safety.py::test_a_file_deleted_after_the_proposal_is_not_recreated` and `tests/test_finisher_write_safety.py::test_through_warden_a_concurrent_change_puts_the_whole_finish_back`. The control, `tests/test_finisher_write_safety.py::test_without_the_replace_the_same_concurrent_change_would_have_been_lost`, shows the old behaviour losing the other writer's text.
- **Every proposed edit has a record, and the same tree gives the same proposal.** `Burnish.records` holds, per edit, the hash of the text read and of the text proposed, the lines that change, why, the protected-path decision, the scope and the baseline, and the proposal's `architectural_reason` carries them; `Burnish.stale` names every file changed since: `tests/test_finisher_write_safety.py::test_every_proposed_edit_has_a_record_that_matches_it`, `tests/test_finisher_write_safety.py::test_stale_names_every_file_changed_deleted_or_created_since_the_proposal` and `tests/test_finisher_write_safety.py::test_the_same_tree_gives_the_same_proposal_and_records_every_time`. An absolute, escaping or protected edit from any part of the finisher is dropped before it is proposed: `tests/test_finisher_write_safety.py::test_an_unsafe_edit_from_any_part_of_the_finisher_is_dropped_at_the_boundary`.
- **The finisher is a fixed point and edits only between its own markers.** `tests/test_stable_and_careful.py::test_finishing_its_own_output_five_times_changes_nothing`, `tests/test_stable_and_careful.py::test_the_generated_section_is_replaced_only_between_its_markers` and `tests/test_second_red_team.py::test_the_authors_text_is_kept_byte_for_byte_when_the_block_is_added`.
- **The finisher leaves alone what Warden and the Judge would reject.** Test files, CI files, vendored and generated code, fixture and specimen folders, and anything that is or lies under a symbolic link get no edit: `tests/test_second_red_team.py::test_a_protected_file_is_never_proposed_even_for_whitespace`, `tests/test_second_red_team.py::test_a_vendored_or_generated_directory_is_never_proposed` and `tests/test_no_edit_through_a_link.py::test_the_guard_drops_any_edit_whose_path_is_or_lies_under_a_link`. `tests/test_second_red_team.py::test_burnish_agrees_with_warden_about_what_is_protected` compares the list with the installed Warden's.
- **It runs inside the real Warden.** Five tests drive the finisher through the pinned Warden's tag team, the two concurrency tests above and these three: `tests/test_finisher.py::test_through_warden_the_code_is_tidied_and_the_readme_keeps_the_authors_words`, `tests/test_finisher.py::test_nothing_to_finish_means_no_proposal` and `tests/test_stable_and_careful.py::test_through_warden_a_second_finish_proposes_nothing`. They follow Warden's held-result rule: a finish that is not a full `ACCEPT` is put back and held, and the test keeps it with a grant before checking the result. `tests/test_warden_pin.py::test_burnish_declares_the_contract_of_the_warden_it_is_pinned_to` checks the contract number.
- **Burnish imports Warden's shapes and no other role.** `tests/test_independence.py::test_no_module_imports_another_role` and `tests/test_independence.py::test_no_burnish_module_counts_tests`.
- **The pins and the CI toolchains are checked.** Warden is a full commit, CNS is a release tag, each pin comment names the release installed (`tests/test_release_hygiene.py::test_every_git_dependency_is_a_full_commit`, `tests/test_release_hygiene.py::test_the_release_in_each_pin_comment_is_the_release_installed`). The Rust release and the g++ and cmake majors are asserted before the build (`tests/test_release_hygiene.py::test_the_rust_job_installs_the_pinned_toolchain_and_asserts_it_before_linting`, `tests/test_release_hygiene.py::test_the_cpp_job_prints_and_asserts_the_compiler_and_cmake_versions_before_building`).
- **The two other language exemplars build.** The `rust` job runs `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings` and `cargo test --locked`. The `cpp23` job builds with GCC 13 and `-Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror`, then runs `ctest`. All three exemplars read the same `exemplars/vectors.txt`.
- **A pin or a dependency in an extra is read, not ignored.** `tests/test_drift_extras.py::test_a_pin_that_pyproject_declares_in_an_extra_is_not_a_contradiction`, `tests/test_drift_extras.py::test_a_module_declared_in_an_extra_is_not_called_undeclared` and `tests/test_drift_extras.py::test_the_same_dependency_claim_said_twice_is_reported_once`. On 2026-10-24, with this release, `burnish critic` ended 0 on SWIZZLE 3f35dad and ghost_tools 5a9154d, where it had ended 1 on both.
- **A test count written with a separator, a k or a number word is read.** `tests/test_count_forms.py::test_a_thousands_separator_of_any_common_kind_gives_the_whole_number`, `tests/test_count_forms.py::test_a_k_means_a_thousand` and `tests/test_count_forms.py::test_a_number_word_is_a_count`.
- **The generated section states no number that goes stale.** `tests/test_block_has_no_snapshots.py::test_the_section_carries_no_number_that_drifts_with_the_target` renders it for a green and a red suite and finds no count, pin or version in it. `tests/test_block_has_no_snapshots.py::test_the_section_matches_nothing_a_sibling_repository_forbids_in_a_readme` checks four representative cases against the patterns that the README tests of ghost_tools, SWIZZLE, ASSAY, DRAFTER, JUDGE, WARDEN and WATCHER_MCU fail on. The patterns are copies, with the source test named beside each. The README Burnish compiles for a repository that has none is held to the same patterns: `tests/test_block_has_no_snapshots.py::test_a_compiled_readme_matches_nothing_a_sibling_repository_forbids`.
- **This README is held to its own rules.** `tests/test_readme_ledger.py` fails if a required section is missing, if a marketing word comes back, if a test this README names does not exist, or if a version or date in the ledger below disagrees with `CHANGELOG.md`.

## What does not work, or is not proven

- **Most of the criteria are not built.** Naming, narrative comments, inline architectural comments, guards and function splits are designed (`PA`, `PB`, `PC`, `R1` to `R4`) and have no rewriter. Today the code tidy removes trailing whitespace and adds a missing final newline, and nothing else. `burnish criteria` prints which criteria are implemented and which are only designed.
- **Rust and C++23 code is not checked by Burnish.** Their criteria are written down, and each has one small exemplar built by that language's own tools in CI. That shows two programs build and agree on one vector file. It does not show Burnish can judge anyone else's Rust or C++.
- **The C++ exemplar is proven on one compiler.** CI builds it with GCC 13 only. On 2026-10-22 I built it with Clang 18.1.3 and libstdc++ 13 and it failed (`no member named 'unexpected' in namespace 'std'`), as `docs/languages/cpp23.md` says. Clang with libc++, a newer libstdc++ and MSVC were not tried. No test holds the Clang result.
- **`finish` does not run on Windows.** CI runs the Python job on `ubuntu-latest`, `windows-2025` and `macos-15`. Warden, which only `finish` needs, locks files with `fcntl`, which Windows does not have, so on Windows Warden cannot be imported. There the tests that need Warden are left out by name in `tests/conftest.py`, not with skip markers, and everything else runs. Some tests in `tests/test_cli_delivery.py` carry conditional skip markers (a system without POSIX pipes, a machine without `/dev/full`); on Linux none is skipped, and on macOS and Windows some are, because those systems lack what they stage. No test uses `xfail`.
- **Ghost Tools still reports findings on this repository.** The circuit run recorded 38 at the start and 38 at the end, none new, at 0.3.11 and again at 0.3.12 (see Self-hosting). They have not been worked off, and the Judge accepts because none is new. Their kinds are not listed here; run Ghost Tools to see them.
- **Whether a function runs is not checked.** An import is judged by where it sits, not by how it is used. Since 0.3.29 a module imported inside a function and declared nowhere leaves a claim that nothing else is needed "not confirmed", which counts as unsupported; it is never called a contradiction, because the function may never run. A module behind a `try` that expects the import to fail, or under `TYPE_CHECKING`, still counts as optional even if the code always reaches it.
- **Burnish alone does not govern a change.** It needs Warden, a human grant, something that proposes the change (the claim seat or a Drafter) and the other instruments. Through the real Warden, only the tests named above exercise the finisher. The recorded runs of the whole loop with Burnish in its seat (Warden's `docs/REGISTRY.json`, rows 3 to 5, dated 2026-10-14, Warden 0.11.0 and 0.11.1) used scratch repositories and fresh clones of the circuit's own repositories, and nothing from them was committed. No real outside repository has been transformed by the loop with Burnish in its seat.
- **The finisher's write safety has three edges.** First, a `write` is used where there was no text to match (a README that did not exist, or an empty file), and Warden applies a `write` whatever is there, so a file someone else creates in that moment is overwritten; closing that needs Warden to check a `write` against the file's absence, which is Warden's to change. Second, text another writer only added before or after the original is kept, merged with the finish, not refused (`tests/test_finisher_write_safety.py::test_text_added_around_the_original_after_the_proposal_is_kept_not_lost`). Third, the audit hook sees what Python reports, not what native code does. A Warden finding, not Burnish's: when a run does not end in a full `ACCEPT`, Warden puts the whole folder back as it found it, which also undoes a change another writer made during the run (seen 2026-11-27 with Warden 1.0.0 on a folder outside git; not tested in a git repository).
- **The top README tier is Burnish's own standard.** The minimum and strong tiers come from the sources listed in `docs/README_STANDARD.md`. The over-the-top tier is a synthesis the standard says it sets for itself, not a rule any source states. The critic reads one README and the files it links to; it does not fetch URLs and cannot tell whether prose is clear.
- **The critics find claims by phrasing.** Details are under Known defects. The claims critic catches every planted defect in `docs/PLANTED.md` except one in the hard group, which that file records as a miss, but that collection is small and was written by this project, so it does not show how the critic reads READMEs written by others.
- **Burnish's section still quotes unbacked status phrases.** When a README makes an unbacked status claim, the generated section repeats the words with a note that no measurement backs them (`tests/test_stable_and_careful.py::test_a_readme_that_claims_more_tests_than_were_measured_is_told_so_and_left_as_written`). On 2026-10-14 a Ghost detector once read that quote as a new claim and the run was rejected (see the ledger, 0.2.0). That was fixed on Ghost's side. Whether the current Ghost reads the quote again is not tested here.
- **The census of unread claims matches words.** It lists a present-tense sentence that holds a word of a class (Python version, platform, dependency version, speed, security, compatibility, finished features, build or deploy, coverage) and a claim verb, and leaves out headings, history, dated sentences, wishes, rules, quotations and reported speech. So it lists some sentences that are not claims, misses claims written in other words, and reads a table one cell at a time. A sentence a check read leaves the list; another sentence on the same line stays. On this README `burnish critic .` lists 9 sentences (counted 2026-12-10; no test holds the number), and `tests/test_claims_census.py` tests how the census reads.
- **The Python version check reads word lists and a few file shapes.** It takes a minimum, a range or a list after the word Python, and skips history, wishes, rules, quotations, reported speech, headings, table cells and blockquotes, so "| 3.9 | works |" is not read. It reads `requires-python` only as plain comparisons (a marker or `===` leaves nothing contradicted), and CI only as `python-version` or `python` keys in `.github/workflows`; `setup.cfg`, `setup.py`, `tox.ini` and other CI are not read. An unquoted 3.10 in a matrix is the number 3.1 to YAML and backs nothing (`tests/test_python_version_claims.py`).
- **The dependency version check reads `pyproject.toml` and shapes of sentence.** It takes "Pinned to NAME V", "NAME is pinned to V", "Requires/Needs/Depends on NAME V" (with "or newer", "or later", "+" or ">="), and lists of them. A range written with `~=`, `===`, a wildcard, a pre-release or a URL is not compared, a README floor lower than the declared floor is left not settled, and alternatives ("requests 2 or httpx 1") are not read. It does not read requirements files, constraints files, lock files, extras beyond saying they are not runtime, or the version installed anywhere (`tests/test_dependency_claims.py`).
- **The platform check reads word lists and `runs-on` labels.** It knows Linux, macOS and Windows; a sentence naming another system (POSIX, Unix, FreeBSD, WSL) is not read. It reads CI only in `.github/workflows`, and a runner only as a GitHub-hosted image name (`ubuntu-`, `windows-`, `macos-`); a self-hosted runner, a label list, a group, a job with an `if:` of its own and a job with a step that runs only on some systems back nothing. A job counts only when a line in it installs the project or runs pytest, tox or nox. A CI job set up on a system does not show it passed there or which tests it ran (on Windows this repository leaves out the tests that need Warden). Release notes are dated by the version line above them, not in the sentence, so a present-tense sentence in old notes is read as current (`tests/test_platform_claims.py`).
- **A mention of a version or a count that the critics skip is not checked.** Counts about a file, a table row, a version or a named subject are only counted, never judged.

## Known defects (open)

- **`check` still flags some names a library cannot change.** Since 0.5.6 a CapWords function that a class-named decorator turns into an object (`@_SpecialForm def Self`) keeps its name. A CapWords factory function with no such decorator (`NamedTuple`, `IntVar`) and a lower-case class used as a callable (`deprecated`, `sentinel`) are still reported by PY-NAME: 4 findings in typing_extensions in the outside run. PEP 8 allows both. No test holds this yet.
- **The test-count check misses wordy counts.** It reads digits (with a comma, dot, space, apostrophe or underscore between thousands), a number of thousands such as "1k", and number words from two to 999 ("twelve", "twenty-one", "two hundred"). It does not read "about a thousand tests pass", "a couple of hundred tests pass", "1.5 million tests pass" or a number worded above 999, and none of those is misread as a smaller count (`tests/test_count_forms.py::test_wordier_counts_are_still_missed_and_never_misread_as_a_smaller_number`). `tests/test_readme_ledger.py::test_the_worded_test_count_gap_is_still_open` holds this sentence to the code: it fails the day the gap closes, so this line must then be removed.
- **The ceiling and approximate readings use a short list of words.** A ceiling is read after "under", "fewer than", "less than", "below", "at most", "up to" or "a maximum of", and only when the sentence ends right after "tests" or goes on to "in total", "exist", "collected" or "in the suite". "No more than" and "not more than" are read as denials and left alone. A ceiling on a count said to pass ("under 5 tests pass") is not judged, because a collected count cannot say how many pass. An approximate count is read after "about", "around", "roughly", "nearly", "almost", "approximately", "approx" or "circa" or a tilde. `tests/test_count_bounds.py` holds each of these.
- **A claim that the suite passes is read in a few more ways than it is judged.** A claim scoped to one platform ("the tests pass on Windows") is read as about the whole suite, so a measured suite that failed elsewhere contradicts it. The shapes "every test", "the tests", "the test suite" and "no tests fail" are read in the present tense only: "the tests passed in 0.5.20" is history and is not read, though "all tests passed" is. A condition in another clause than the claim ("once the build is done, all tests pass") is still read. No test holds these yet.
- **Python files that start with a byte order mark are skipped, not tidied.** Warden's own syntax check cannot read them, so the file is left alone and a note says so (`tests/test_stable_and_careful.py::test_a_python_file_with_a_bom_is_left_alone`).
- **A README that ends inside an unclosed code block is left alone,** so it gets no generated section (`tests/test_stable_and_careful.py::test_a_readme_that_ends_inside_a_code_fence_is_left_alone`).
- **A `README.rst`, `README.txt` or `README` with no extension is not changed.** Burnish says so in its notes and reports a count mismatch there, but writes no section (`tests/test_stable_and_careful.py::test_an_unsupported_readme_is_not_converted_and_no_markdown_one_appears`).
- **The protected-file list is a copy of Warden's.** A change in Warden's guard needs a change in `burnish/files.py`. The test that compares the two runs against the installed Warden, so it catches drift when the Warden pin moves (`tests/test_second_red_team.py::test_burnish_agrees_with_warden_about_what_is_protected`), not between pin moves.
- **A file nested deeper than Python can compare is read by `check` and left alone by `finish`.** An unbroken run of unary minus signs thousands long parses on some Python versions and not on others. Where it parses, `check` reports it like any file while `finish` leaves it untidied and says it is nested too deeply to tidy safely; where it does not, `check` reports that the file could not be parsed. Neither crashes (`tests/test_small_fixes.py::test_check_and_finish_both_name_a_file_that_is_too_deep`). They do not give the same answer for the middle depths.
- **The patterns that guard the generated section are copies.** They were read from the other repositories' README tests on 2026-10-23. If one of those tests changes, `tests/test_block_has_no_snapshots.py` does not notice; a person has to copy the new pattern.
- **The README critic's size details are not in the section.** A gap whose reason holds a number (for example how many lines a README has) is written with its rule and plain reason and without the number, so a reader of the section does not see how long the README was. The command line still prints the number.
- **The exact cmake release is not pinned.** The `cpp23` job asserts the cmake major version only, because the runner's cmake changed between runs. Pinning the release would need a pip-installed cmake.
- **A broken stderr is out of scope.** If the one-line message about an undelivered report cannot be written either, the exit code is all there is. No test holds this.
- **`RM-LIMITS` is a heading match.** It passes when any heading matches a fixed pattern (for example "Limitations" or "does not"), whatever the section says, and fails real limits written under a heading that does not match, such as "Limits". It does not judge what the section says.

## What broke and how it was fixed

Newest first. Each entry says what was wrong, how it was found when that is known, the version that fixed it, and what now stops it coming back: a named test, or "no test yet". The sources are `CHANGELOG.md`, `git log` and the tests. Where a fix was incomplete or wrong, the entry says so. Open problems are under "Known defects (open)". Before 0.3.0 the version string stayed 0.2.0 while the work went on, so the entries under 0.2.0 carry the dates and commits of the fixes.

**0.5.23** (2026-11-28)
- *A README could say that all tests pass, with nothing measured, and still end PASS.* An unbacked count such as "12 tests" ends INCOMPLETE, but "All tests pass" got a row marked not settled and the outcome stayed PASS; "Every test passes", "The tests are green" and "No tests fail" were not read at all. Found on 0.5.21 and listed as open in 0.5.22. Now every one of these is one claim kind: with no measured suite it ends INCOMPLETE (exit 4) whether or not a collected count was given, because a collected count says how many tests exist, not whether they pass; a clean measured suite agrees and a failing one contradicts, as before (the owner's choice A). Red-teaming the first version found four false readings, fixed before the pull request: a condition ("once all tests pass"), an instruction ("make sure the tests pass"), "pass" as motion ("passes through the fixture", "No tests fail to collect") and history ("the tests passed in 0.5.20") are not claims. Two effects to expect: a README that says all tests pass and has no measurement moves from PASS to INCOMPLETE, and `readme-critic` now lists such a sentence under the claims the tree cannot back and exits 1, as it already did for an unbacked count. Guard: `tests/test_green_claims.py`, written and shown failing before the fix.

**0.5.22** (2026-11-28)
- *A README could say "under 5 tests" or "about 20 tests", be true, and fail.* The test-count reader knew only "at least" and "over"; any other word before a number left an exact count, so "The suite has under 5 tests" failed with 2 collected, "Fewer than 100 tests exist" failed with 20, "About 20 tests" failed with 19 or 21, and "Up to 5 tests run in parallel" failed with 20 though it says nothing about the suite's size. That is a FAIL that is not a contradiction. Found by pressure-testing 0.5.21 for Campaign 2, part 6. Now a ceiling on the suite's size is broken only by a collected count above it, an approximate count is never judged, and a ceiling about something else is left alone (the owner's choice A). Red-teaming the options found three faults in the first plan, fixed before building: an invented "far off" tolerance for approximate counts (they are not judged at all), a ceiling word taken from sentences about something other than the suite's size, and the open or closed edge. Guard: `tests/test_count_bounds.py`.

**0.5.19** (2026-11-28)
- *A README could pin or require a dependency version the project does not allow, and pass.* "Requires requests 2.31 or newer" next to `requests<2` ended PASS, listed only as unread, and "Pinned to requests 2.31.0" was called a missing git pin and failed a correct README. Found by pressure-testing 0.5.20 for Campaign 2, part 5. Now a version a README pins or requires is compared with the declared requirement, which can back it, and is contradicted only when the declared range rules it out (the owner's choice A, support only). Red-teaming the change found one more fault, fixed in it: a sentence pinning a git dependency was read as a version claim and raised a false alarm on a planted repository. The git-pin check also read a quoted example as the README's own claim, so the README could not show its own examples; quotations are now skipped. Guard: `tests/test_dependency_claims.py::test_a_contradiction_names_the_declaration_and_the_readme_line`, `tests/test_dependency_claims.py::test_a_pypi_pin_is_no_longer_called_a_missing_git_pin` and `tests/test_dependency_claims.py::test_a_git_pin_is_still_checked`.
- *A README could say it runs on Windows and that Windows is not supported, and pass.* Platform sentences were only listed as unread. Found by pressure-testing 0.5.18 for Campaign 2, part 4. Now a platform claim about the whole program is compared with the Operating System classifiers and the CI jobs that run the project, which can only back it, and a README that says both is contradicted on both lines (the owner's choice A). Red-teaming the change found four more faults, fixed in it: a runner image name (`windows-2025`) was read as a system, "Tests run on" took "tests" for the verb, "Windows is not supported for the finish command" was read as about the whole program, and a sentence a check read took every other sentence on its line off the census. Guard: `tests/test_platform_claims.py::test_a_readme_that_says_both_is_contradicted_and_names_both_lines`, `tests/test_platform_claims.py::test_ci_on_windows_and_one_command_not_on_windows_do_not_clash` and `tests/test_platform_claims.py::test_only_the_sentence_read_leaves_the_census_not_its_whole_line`.

**0.5.17** (2026-11-28)
- *A program that quits without a package was read as running without it.* A `try` around `import warden` counted as a guard even when its handler called `sys.exit`, so "the tool runs without warden installed" was SUPPORTED for a program that cannot start without Warden. Found by red-teaming the guard rule. Now a handler that stops unconditionally is no guard. Guard: `tests/test_guard_that_stops.py::test_a_guard_that_exits_at_start_means_the_package_is_needed`.

**0.5.16** (2026-11-28)
- *A planted trap held a false sentence, and three planted histories named versions later than their project.* trap-16 said only `demo finish` loads the finisher while its demo had no `finish` command, so it passed only because the pronoun rule skipped it; hard-15, trap-15 and trap-17 gave version 0.1.0 while their history named later versions. Found by the independent review of the twelve unverified entries (`docs/PLANTED.md`). The cases now match their code and their history; the key and the score are unchanged. Guard: `tests/test_planted.py`.

**0.5.15** (2026-11-28)
- *A README could claim a Python version pip refuses, and pass.* "Works on Python 3.9 or newer" next to `requires-python = ">=3.11"` ended PASS, listed only as unread. Found by pressure-testing 0.5.14 for Campaign 2, part 3. Now pip's range is compared with the claim and such a claim is contradicted. Guard: `tests/test_python_version_claims.py::test_a_floor_below_requires_python_is_contradicted`.

**0.5.14** (2026-11-27)
- *A README full of claims nothing checks could pass in silence.* A test README saying it works on Python 3.9 (its `requires-python` says 3.11), runs on Windows and that Windows is not supported, and that it is fast, secure, compatible, complete and deployable ended PASS with an empty claims section. The cause is the one behind the Warden miss: a sentence no check has a shape for is never read, and nothing said so. Found by pressure-testing 0.5.13 in Campaign 2, part 2. Now such sentences are listed under "Claim-like, not read" with their lines; they change no outcome. Guard: `tests/test_claims_census.py::test_the_critic_lists_every_unread_claim_and_still_passes`.
- *The method line of an absolute named five phrases while seven were matched.* "100% secure" and "fully tested" were matched under a method that did not name them. The method is now written from the list itself. Guard: `tests/test_claims_census.py::test_the_absolute_method_names_every_phrase_it_matches`.

**0.5.13** (2026-11-27)
- *A false sentence about Warden passed the claims critic.* 0.5.11's README said every command imports Warden and stops without it, false since 0.5.0, while another line of the same README said the opposite. The critic read no claim that a program needs a package, so the sentence was never checked and nothing said it was skipped. Found by Campaign 2 of the 9.5 mission. Now such sentences are a claim kind of their own, judged by what the entry points load at start, and every row carries one of six verdict states. Guard: `tests/test_claims_verification.py::test_the_old_warden_sentence_is_now_contradicted_by_burnish_s_own_tree` and `tests/planted/catch-11-every-command-needs-warden.txt`.
- *True dependency sentences were called contradicted, and dated counts were judged as current.* "No runtime dependencies besides CNS", "Apart from CNS, ..." and "not dependency-free" made the critic FAIL; "All 30 tests pass as of v0.3" was compared with today's suite. Found by probing the 0.5.12 critic in Campaign 2. Guard: `tests/planted/hard-14-dependency-exceptions-and-denials.txt` and `tests/planted/hard-15-dated-counts.txt`.
- *Absolutes written other ways were missed.* "100 % coverage", "100% secure" and "fully tested". Found the same way. Guard: `tests/planted/hard-16-absolutes-written-other-ways.txt`.

**0.5.11** (2026-11-27)
- *A finishing proposal could overwrite a change made after it.* Every finisher edit was a `write`, and Warden applies a `write` whatever the file holds, so a README or module edited by someone else between the proposal and Warden's apply was overwritten without a word. Found by Campaign 3 of the 9.5 mission, by reading Warden 1.0.0's apply and then running it. Edits to files that exist are now a `replace` of the whole text as read, which Warden refuses when that text has changed; a `write` is left only where there was nothing to match. The same campaign proved that `finish` writes nothing (the read-only proof had left it out), gave every proposed edit a record with its hashes, and put one boundary before every proposal. Guard: `tests/test_finisher_write_safety.py::test_through_warden_a_concurrent_change_puts_the_whole_finish_back`, `tests/test_finisher_write_safety.py::test_without_the_replace_the_same_concurrent_change_would_have_been_lost` and `tests/test_finisher_write_safety.py::test_the_tripwire_blocks_a_finisher_that_writes`.

**0.5.10** (2026-11-26)
- *Nothing had been run on Windows or macOS.* CI ran the Python job on Linux only. Found by items 27 and 28 of the remediation plan. Running it on both turned up no fault in Burnish: four tests assumed Linux (a file name that differs only in case is a different file, text is written with Linux line endings, a link's target uses a forward slash, and every permission change is recorded) and were corrected; and Warden, which only `finish` needs, cannot be imported on Windows because it uses `fcntl`. The owner chose to run everything else on Windows: the tests that need Warden are left out there by name, and a guard runs each one with Warden blocked and installed to show Warden is what it needs. All nine Python jobs (three systems, three Python versions) pass, as do Burnish's checks of itself on each. Guard: `tests/test_windows_list.py::test_each_entry_left_out_on_windows_fails_without_warden_and_passes_with_it`, `tests/test_windows_list.py::test_every_test_file_that_imports_warden_at_the_top_is_left_out_on_windows`, `tests/test_stable_and_careful.py::test_a_lowercase_readme_is_edited_in_place` and `tests/test_read_only.py::test_every_command_reads_the_everything_tree_rather_than_refusing_it`.

**0.5.9** (2026-11-26)
- *Nothing showed that the read-only commands write nothing.* The only guard looked for four writing calls by name in the package source; another way to write, or a write made outside the tree, would have passed. Found by item 19 of the remediation plan. Now every command but `finish` runs, with its options, on every planted repository, every CNS example tree and one tree with a bit of everything, under two checks: a before-and-after record of the whole tree, and an audit hook that blocks any write anywhere on the machine during the run (the owner's choice). Each command also runs once as a real process. Planted writes of each kind show both checks work, and a new command fails a test until it is placed in one list or the other. No write was found. This is shown on Linux only, and not for `finish`. Guard: `tests/test_read_only.py::test_every_read_only_command_leaves_the_tree_exactly_as_it_was_and_writes_nowhere`, `tests/test_read_only.py::test_as_a_real_process_every_read_only_command_leaves_the_tree_exactly_as_it_was`, `tests/test_read_only.py::test_every_command_is_either_read_only_or_named_out_of_scope` and `tests/test_read_only.py::test_the_tripwire_blocks_a_write_outside_the_tree_that_the_photo_cannot_see`.

**0.5.8** (2026-11-26)
- *The CNS analyser decided from mentions and folder names.* Any text that named CNS, a README line or a comment, made it recommend an adapter, so a README saying a tool does not use CNS got one; a folder named `CNS` or `composition-engine` decided the answer, so an identical copy of CNS in a folder with another name was told to build an adapter; "defer" was never given; and no recommendation said what it rested on. Found by items 16 to 18 of the remediation plan and confirmed by running it. Now the answer comes from evidence alone: a project named cns is CNS; a tree that neither imports cns outside the tests nor declares it gets no action; one that does only one of the two gets defer; one that does both gets an adapter. Internal convergence is never recommended from these readings (the owner's choice), and the adapter's reason says what evidence it would take. Each recommendation carries its evidence, method, what was not read and what would change it. Run on real trees: CNS gets no action, and Warden, swizzle and Burnish get an adapter. Guard: `tests/test_cns_examples.py::test_each_example_gets_its_known_answer_whatever_the_folder_is_called`, `tests/test_cns_examples.py::test_each_recommendation_lists_the_evidence_it_required` and `tests/test_cns_readonly.py::test_a_retired_repository_is_judged_by_its_evidence_not_its_folder_name`.

**0.5.7** (2026-11-26)
- *No person had reviewed the outside run.* Item 33 asks for misses and false alarms counted against a human reviewer, and only an AI model had reviewed the 0.5.4 run. Found in the remediation plan. Now the owner has reviewed the README side, 14 questions, and agreed with the AI reviewer on all of them, which confirms one miss, no wrongly flagged claim, and one wrong brochure call; the record is `docs/validation/2026-11-26/HUMAN_REVIEW.md`. The `check` sample is still reviewed by the AI model only. Guard: `tests/test_validation_records.py::test_every_record_validation_md_links_exists`.

**0.5.6** (2026-11-26)
- *Three kinds of wrong finding from the outside run.* `check` asked for a docstring on `@overload` stubs, which by convention have none (20 findings); it called CapWords functions that a class-named decorator turns into a typing special form badly named (13 of the 17 PY-NAME findings in typing_extensions); and the critic did not read "100% test coverage" as the "100% coverage" absolute. Found by the outside validation (0.5.4, `docs/VALIDATION.md`). Now the stubs are skipped, those names are kept as PEP 8's "reflect usage" rule asks, and "100% coverage" may have test, code, line, branch or statement in the middle. Re-run on the same five: 474 `check` findings became 441, and urllib3 ends INCOMPLETE because its coverage claim is now read and nothing this run reads backs it. Four PY-NAME findings remain, under Known defects. Guard: `tests/test_checks.py::test_an_overload_stub_needs_no_docstring_and_the_function_it_types_still_does`, `tests/test_checks.py::test_a_capwords_function_a_class_decorator_turns_into_an_object_keeps_its_name` and `tests/test_planted.py::test_the_critic_scores_as_the_key_records` (`tests/planted/hard-12-coverage-with-a-word-inside.txt`, no longer a recorded miss).

**0.5.5** (2026-11-26)
- *A critic FAIL on an outside repository usually meant house style, not a false claim.* A README with a brochure word, or a pip install line and no "does not" anywhere, made the claims critic FAIL. In the first outside run that was the only cause of all three FAILs, and a reader of the outcome would take FAIL to mean something is false. Found by the outside validation (0.5.4, `docs/VALIDATION.md`). The owner chose to take the rule out of the outcome: it is now a note under "What is still ugly" that names the word and line and points to the README critic's RM-LIMITS, which judges the same thing. A FAIL now means evidence contradicts a claim or the tree breaks a rule. Re-run on the same five at the same commits, all five end PASS. Guard: `tests/test_outcome.py::test_a_brochure_readme_with_nothing_contradicted_passes_and_names_the_style_note`, `tests/test_provenance.py::test_a_brochure_readme_points_at_the_word_that_made_it_one` and `tests/test_planted.py::test_the_critic_scores_as_the_key_records` (the trap `tests/planted/trap-13-brochure-readme.txt`).

**0.5.4** (2026-11-26)
- *Nothing showed how Burnish does on repositories it was not built for.* Every test and run so far was on this project's own trees or its planted collection. Found by items 32, 33 and 35 of the remediation plan. Now `docs/VALIDATION.md` records a blind run on five popular Python libraries chosen by a rule written before any run, with every output and the commit of each repository in `docs/validation/2026-11-26/`, and a first review by an AI model; a person has not reviewed it yet. It found that every FAIL came from the brochure rule rather than a false claim, one missed absolute, and two patterns of wrong `check` findings, all listed under Known defects. Guard: `tests/test_validation_records.py::test_every_record_validation_md_links_exists`, `tests/test_validation_records.py::test_every_repository_in_a_run_has_its_three_outputs_and_its_commit_on_record` and, for the missed absolute, `tests/test_planted.py::test_the_critic_scores_as_the_key_records`.

**0.5.3** (2026-11-26)
- *The claims critic misread sentences in tables, after some lead-in words, and in quotation marks.* It missed a wrong count in a table cell; it read a claim after "not just ... but", "not small:", "No one disputes it:", "Without exception,", "If you clone it,", "As of today," or "was rewritten; it now has" as a denial, a wish or history; it did not know "depends on nothing" or "Dependencies: none" as saying a package needs nothing else; and it flagged a status phrase inside quotation marks and a count that belongs to one module. Found by the planted-defect collection (0.5.2), item 13 of the remediation plan. Now a table cell ends a count, those lead-ins no longer hide a claim, a colon or semicolon starts a new clause, "now" after a past word brings a sentence back to the present, a phrase in double quotation marks is a mention, "the parser module has" counts one module, and the two phrasings are read. Guard: `tests/test_planted.py::test_the_critic_scores_as_the_key_records`, which now expects no misses and no false alarms, and `tests/test_planted.py::test_docs_planted_states_the_scorecard_the_key_records`.

**0.5.2** (2026-11-26)
- *The claims critic had no fixed yardstick.* A change to how it reads claims could catch more, or flag what it should not, and nothing would show which. Found by item 34 of the remediation plan, which comes before item 13 (better claim reading). Now `tests/planted/` holds 30 small repositories with planted defects and an answer key that also records today's result, scored as catches, misses and false alarms; a result that differs from the key in either direction fails until the key records it. `docs/PLANTED.md` has the totals and what is still missed. Guard: `tests/test_planted.py::test_the_critic_scores_as_the_key_records`, `tests/test_planted.py::test_every_answer_key_is_well_formed` and `tests/test_planted.py::test_docs_planted_states_the_scorecard_the_key_records`.

**0.5.1** (2026-11-26)
- *The role section still said Burnish depends on Warden.* 0.5.0 made Warden the `finisher` extra, but the "Depends on" line under Role within ≡TACK was not changed with it. Found while repositioning the README as a Python checker (Campaign D of the remediation plan). It now names CNS as the dependency and Warden as the finisher extra. Guard: `tests/test_without_warden.py::test_the_readme_role_section_names_warden_as_the_finisher_extra`.

**0.5.0** (2026-11-26)
- *Every command needed Warden, though only the finisher uses it.* The command-line tool loaded the finisher at start, so without Warden installed `check`, `critic`, `readme-critic` and even `--version` failed with an import error. Burnish left the circuit on 2026-10-29 and its standalone checkers are what is still used. Found by item 31 of the remediation plan and confirmed in an environment with no Warden. Now only `burnish finish` loads the finisher; without Warden it says what is missing and exits 2. Warden moved from the runtime dependencies to the `finisher` extra, so a plain install brings only CNS. Guard: `tests/test_without_warden.py::test_a_standalone_command_runs_without_warden`, `tests/test_without_warden.py::test_finish_without_warden_says_what_is_missing_and_exits_2`, `tests/test_without_warden.py::test_warden_is_the_finisher_extra_and_not_a_runtime_dependency` and `tests/test_without_warden.py::test_only_the_finisher_imports_warden`.

**0.4.4** (2026-11-26)
- *A pin or dependency claim in a tree with no `pyproject.toml` passed.* Nothing was checked and nothing was said, so the critic ended PASS. Found in the Nov 25 audit of the outside remediation plan (item 47 of the plan that replaced it). Now each kind of claim is reported as not checked and the critic ends INCOMPLETE; `readme-critic` lists it with the other claims it cannot back. Guard: `tests/test_drift.py::test_a_tree_without_pyproject_leaves_its_pin_and_dependency_claims_unchecked` and `tests/test_outcome.py::test_pin_and_dependency_claims_with_no_pyproject_end_incomplete`.
- *A pin could move with no CHANGELOG entry.* After 0.3.27 the Warden and CNS pins moved twice and no test noticed; the moves were recorded later, under 0.3.28. Found in the same audit (item 46). Now every git pin's ref must be named in the CHANGELOG. Guard: `tests/test_release_hygiene.py::test_every_git_pin_is_named_in_the_changelog`.

**0.4.3** (2026-11-26)
- *A README compiled from nothing stated a module count and the package version.* For a repository with no README, Burnish builds one from the tree, and after the first finish it belongs to the author, so nothing corrects it: "Python modules in this tree" and the version went stale at the next new file or release, and no test held the compiled body to the patterns the sibling repositories fail on. It was listed under Known defects; item 7 of an outside remediation plan asked for it to be closed. Now the body says the version is the one `pyproject.toml` declares and points at the module list instead of counting it. Guard: `tests/test_block_has_no_snapshots.py::test_a_compiled_readme_matches_nothing_a_sibling_repository_forbids`, `tests/test_block_has_no_snapshots.py::test_a_compiled_readme_points_at_the_version_and_lists_the_modules_instead_of_counting_them` and `tests/test_block_has_no_snapshots.py::test_the_readme_draft_command_states_no_version_or_module_count`.

**0.4.2** (2026-11-25)
- *A broken `pyproject.toml` could still end PASS.* When the README made no pin or dependency claim, a `pyproject.toml` that is not valid TOML was only listed under UNKNOWN and the critic ended PASS with exit 0, though the tree's own metadata was never read. Found while testing the 0.4.1 provenance rows; the owner chose INCOMPLETE over FAIL, since nothing is contradicted. Now it ends INCOMPLETE (exit 4). Guard: `tests/test_evidence_gaps.py::test_a_broken_pyproject_with_no_claims_is_incomplete_not_a_pass` and `tests/test_evidence_gaps.py::test_a_broken_pyproject_beside_a_contradiction_is_still_a_fail`.

**0.4.1** (2026-11-25)
- *A finding did not say where it came from.* The critic's report gave a verdict and a sentence, but not the line of the README that made the claim, the line of `pyproject.toml` or the import it was judged against, the method, or what it did not read, so a reviewer had to trust Burnish's reading. A file that did not parse and a `pyproject.toml` that could not be read were not rows at all. Found by item 10 of an outside remediation plan. Now every row carries its provenance and the report prints it. Guard: `tests/test_provenance.py::test_a_pin_finding_names_the_readme_line_and_the_pyproject_line`, `tests/test_provenance.py::test_an_undeclared_import_is_inferred_and_points_at_the_import`, `tests/test_provenance.py::test_a_count_judged_against_warden_names_the_suite_result_as_its_evidence`, `tests/test_provenance.py::test_a_broken_pyproject_names_the_line_the_parser_stopped_at`, `tests/test_provenance.py::test_a_parse_failure_names_the_file_and_the_line_the_parser_stopped_at` and `tests/test_provenance.py::test_a_line_number_is_the_files_own_after_a_generated_block_and_crlf_line_ends`.

**0.4.0** (2026-11-25)
- *The critic gave one answer for "wrong" and "not looked at".* A claim the tree contradicts and a claim nothing could check both ended "This isn't good enough yet." with exit 1, so a reader could not tell them apart. Found by checking an outside remediation plan against the code. Now the outcome is PASS, FAIL or INCOMPLETE, with INCOMPLETE on the new exit code 4. Guard: `tests/test_outcome.py::test_a_claim_nothing_measured_is_incomplete_and_exits_4`, `tests/test_outcome.py::test_a_claim_the_tree_contradicts_fails_and_exits_1` and `tests/test_outcome.py::test_a_contradiction_beside_an_unchecked_claim_is_still_a_fail`.
- *A passing count a collected count allows was taken as fine.* "240 tests pass" with 240 collected raised nothing, though nobody measured whether they pass. Found while writing the outcome tests. It is now unverifiable. Guard: `tests/test_drift.py::test_a_passing_claim_is_refuted_only_when_it_cannot_be_true` and `tests/test_outcome.py::test_a_passing_count_below_the_collected_count_is_incomplete_not_a_fail`.

**0.3.29** (2026-11-25)
- *An import inside a function backed a claim that nothing else is needed.* Since 0.3.13 a module imported inside a function counted as optional, so a README saying the package needs nothing more passed even when that function runs on every use. Found by checking the same plan against the code; the owner chose the strict rule. Now an undeclared module imported inside a function leaves the claim "not confirmed" and unsupported. A guarded import (a `try` that expects it to fail, or `TYPE_CHECKING`) is still optional, and a module declared in an extra or named in the README is still fine. A tree whose README makes such a claim and imports an undeclared module this way now ends `burnish critic` with 1. Guard: `tests/test_drift_extras.py::test_an_undeclared_module_imported_inside_a_function_leaves_the_claim_unconfirmed` and `tests/test_drift_extras.py::test_a_guard_inside_a_function_still_makes_the_import_optional`.

**0.3.28** (2026-11-25)
- *`check` judged files every other command skips.* It kept its own, shorter list of skipped folders, so it reported findings in `vendor`, `third_party`, `fixtures`, `specimens`, `env`, `.tox` and `*.egg-info` folders that the critic and the finisher leave out, and it read a `.py` file that is a link. Found by checking an outside remediation plan against the code. `check` now uses the same walk as the rest. Guard: `tests/test_evidence_gaps.py::test_check_and_the_critic_read_the_same_files` and `tests/test_evidence_gaps.py::test_check_skips_the_folders_every_other_command_skips`.
- *A broken `pyproject.toml` was treated as a missing one.* The claims critic checked neither pin claims nor dependency claims and said nothing, so a README saying the package needs nothing outside the standard library passed unexamined, and `inspect` printed a name and version read line by line as if the file had parsed. Found the same way. Now such a claim is reported as not checked and unsupported, and the problem is named. Guard: `tests/test_evidence_gaps.py::test_the_critic_does_not_call_a_tree_good_enough_when_it_could_not_read_the_claims_evidence` and `tests/test_evidence_gaps.py::test_inspect_says_the_metadata_came_from_a_broken_file`.
- Two pin moves after 0.3.27 had no CHANGELOG entry; they are recorded under 0.3.28. No Burnish code changed in them.

**0.3.27** (2026-11-14)
- The Warden pin moved again, to the Warden whose ghost_tools pin matches ghost_tools' current head, so the circuit installs one Warden commit. No Burnish code changed.

**0.3.26** (2026-11-13)
- The Warden pin moved to Warden 1.0.0 (tag `v1.0.0`). No Burnish code changed.

**0.3.25** (2026-11-12)
- The Warden pin moved again, to the Warden whose ghost_tools pin matches ghost_tools' current head, so the circuit installs one Warden commit. No Burnish code changed.

**0.3.24** (2026-11-11)
- The Warden pin moved to the Warden whose ghost_tools pin matches ghost_tools' head, so the circuit installs one Warden commit. No Burnish code changed.

**0.3.23** (2026-11-11)
- The CNS pin moved from `v2.3.0` to `v3.0.0` (`31cb6f568219ef62cf3748701c895aa086abf1b8`), so the circuit installs one CNS release, and the Warden pin moved with it to the Warden that requires `v3.0.0`. No Burnish code changed.

**0.3.22** (2026-11-11)
- The Warden pin moved to the Warden that ignores `git replace` refs in every git call it makes. No Burnish code changed.

**0.3.21** (2026-11-11)
- The Warden pin moved to the head of Warden's `main`, so that every repository in the circuit names one Warden commit and CNS can install them together. No Burnish code changed.

**0.3.20** (2026-11-04)
- The Warden pin moved to the Warden that refuses a pinned stack manifest which does not name all five circuit members, WARDEN included. No Burnish code changed.

**0.3.19** (2026-10-30)
- *`burnish check` called a file Python cannot compile clean.* `checks.py` read files with `errors="replace"`, so a `.py` file with a literal 0xff byte was repaired in memory and `burnish check` reported "0 finding(s)" with exit 0, while `burnish finish` on the same file said "not valid UTF-8". Found by the round-8 audit. The file is read strictly now: it is a finding that says so, and `check` exits as it does for any finding; `finish` is unchanged. Guard: `tests/test_undecodable_file.py::test_an_undecodable_python_file_is_a_finding_that_says_why`.
- *Text that described the old loop.* The README and `STACK.md` still said the Drafter is needed and that the finisher runs in the loop; they now say the Drafter is optional, Burnish is released from the circuit and Warden seats it only with `--finisher`. No test.

**0.3.18** (2026-10-30)
- The Warden pin moved from `df212db` to `cb45681`. No Burnish code changed.

**0.3.17** (2026-10-30)
- The Warden pin moved from `fade3ca` to `df212db`. No Burnish code changed.

**0.3.16** (2026-10-30)
- The CNS pin moved from `v2.1.0` to `v2.2.0` and the Warden pin from `fe9c8b3` to `fade3ca`. No Burnish code changed.
- 2026-10-31: the CNS pin moved from `v2.2.0` to `v2.3.0` and the Warden pin to the commit named in `pyproject.toml`, so the circuit installs one CNS release, and the Warden pin moved with it to the Warden that requires `v3.0.0`. No Burnish code changed.

**0.3.15** (2026-10-29)
- The CNS pin moved from `v2.0.0` to `v2.1.0` and the Warden pin from `68f2a95` to `fe9c8b3`. No Burnish code changed.

**0.3.14** (2026-10-29)
- The README says the owner released Burnish from the circuit on 2026-10-29. No code, test, history or CI changed.

**0.3.13** (2026-10-24)
Found by the round-6 independent audit of the final release set on 2026-10-23 and 2026-10-24; each item was reproduced before it was changed, on throwaway clones of SWIZZLE 3f35dad and ghost_tools 5a9154d (and also checked on the newer SWIZZLE 6853c92 and ghost_tools 3df51b3).
- *The claims critic ignored optional dependencies.* It read only the runtime dependencies, so `burnish critic` ended 1 on SWIZZLE with "pyproject.toml pins no git dependency" although SWIZZLE pins CNS in its `cns` extra, and on ghost_tools with an `anthropic` that is declared in its `semantic` extra "imported but not declared". Modules SWIZZLE imports lazily (`warden`, `ghost_buster`, `pydantic`) were reported as undeclared dependencies too. The finisher wrote those false disagreements into a README section. Fixed in 0.3.13: extras and dependency groups are read, a claim only an extra backs is listed as supported and said to hold for the optional dependency only, and a module imported only inside a function, behind a `try` that expects the import to fail, or under `TYPE_CHECKING` is optional. Guard: `tests/test_drift_extras.py::test_a_pin_that_pyproject_declares_in_an_extra_is_not_a_contradiction`, `tests/test_drift_extras.py::test_a_module_declared_in_an_extra_is_not_called_undeclared` and `tests/test_drift_extras.py::test_a_module_imported_behind_a_guarded_try_is_optional`. The part of this fix that called an import inside a function optional was wrong, because a function can run on every use, and was reversed in 0.3.29 (see that entry). The limit that remains is under What does not work.
- *The same dependency claim was printed twice.* A README that says "no runtime dependencies" in one place and "no runtime dependency" in another got two identical lines. Fixed in 0.3.13. Guard: `tests/test_drift_extras.py::test_the_same_dependency_claim_said_twice_is_reported_once`.
- *A test count written with a separator, a k or a number word was misread or missed.* "1 374 tests pass" was read as a count of 374 (the first group dropped), and "1.374", "1k" and "twelve" were not read. Fixed in 0.3.13 for separators, a k and number words up to 999; wordier counts are still missed and never misread as a smaller one (Known defects). Guard: `tests/test_count_forms.py::test_a_thousands_separator_of_any_common_kind_gives_the_whole_number` and `tests/test_count_forms.py::test_wordier_counts_are_still_missed_and_never_misread_as_a_smaller_number`.
- *`main()` replaced standard output with None for the caller after a failed delivery.* A test or a library calling it in-process found its stream gone. Fixed in 0.3.13: `main()` leaves the stream as it found it, and the new process entry point `run()` (the console script, `python -m burnish.cli`) still neutralises a dead stream for the flush at exit. Guard: `tests/test_small_fixes.py::test_main_puts_standard_output_back_after_a_reader_left` and `tests/test_small_fixes.py::test_the_process_entry_point_still_neutralises_a_dead_stream_for_the_flush_at_exit`.
- *`burnish check` crashed on a file nested deeper than the parser.* An unbroken run of unary minus signs ended in a RecursionError or MemoryError traceback while `finish` left the file alone. `check` now reports that the file could not be parsed and `finish` gives the true reason. They still differ at middle depths (Known defects). Guard: `tests/test_small_fixes.py::test_check_reports_a_file_the_parser_cannot_take_instead_of_crashing` and `tests/test_small_fixes.py::test_check_and_finish_both_name_a_file_that_is_too_deep`.
- *The claims critic's heading said "Poetry critic"* and a link to a directory was skipped by `check` without a word. The heading now says "Claims critic" and the README says links to directories are not followed. Guard: `tests/test_small_fixes.py::test_the_critic_heading_names_the_claims_critic_not_poetry` and `tests/test_small_fixes.py::test_a_link_to_a_directory_is_not_followed_by_check_and_the_readme_says_so`.
- *The self-hosting paragraph said no fresh run was recorded,* and the README did not say Ghost still reports findings on Burnish itself. Both were stale once the circuit's run was recorded; the paragraph and the Known defects now say what the record holds. Guard: `tests/test_readme_ledger.py::test_the_self_hosting_paragraph_cites_the_record_and_holds_its_numbers`.

**0.3.12** (2026-10-23)
- *The generated section wrote numbers that go stale, and two sibling repositories fail on exactly that.* The section carried the suite's counts (passed, failed, skipped and the rest), how many findings Ghost still reported, how many change cycles ran, the measured counts inside the disagreement sentence, a pin commit inside a drift note and the size of the README going into the finish. SWIZZLE and JUDGE each have a test that fails on a pass count in their README, so the finishing change broke their suites, Warden put it back, and the finisher could never finish either repository (`FINISH_REJECTED`). The four repositories that were accepted kept a number that is wrong at the next new test. Found by running the whole circuit over the circuit's own repositories on 2026-10-22 and 2026-10-23, not by any test here. Fixed in 0.3.12: the section says green or not green, which kinds of finding remain and which checks never ran, and states no count, pin or version. Guard: `tests/test_block_has_no_snapshots.py::test_the_section_carries_no_number_that_drifts_with_the_target` and `tests/test_block_has_no_snapshots.py::test_the_section_matches_nothing_a_sibling_repository_forbids_in_a_readme`. The guard was first written as a failing test, before the fix.

**0.3.11** (2026-10-22)
- *The README stated things that were not true.* It listed "the tidy still reaches test files" as a known defect when the finisher never proposes a test file; it said nothing is `IMPLEMENTED` unless Burnish enforces it when three criteria are `IMPLEMENTED` with Warden as owner; it said no tests are skipped when some carry conditional skip markers; and it said the rules were cut to headings in one edit in Warden, which could not be verified. Found while checking every line of the old README against the tests and the code for this rewrite. Guard: `tests/test_readme_ledger.py`, which holds the sections, the named tests, the ledger dates, the check and tier counts and the skip markers to the tree. A sentence it does not name is still only as good as the author's check.

**0.3.10** (2026-10-22)
- *A closed pipe ended in a traceback.* `burnish readme-critic . --tier over-the-top | head -3` ended in a `BrokenPipeError` traceback (exit 1, or exit status 120 when Python's output is buffered), and so did every command that prints. A closed standard output was a silent exit 0 and a full device was a traceback. The CHANGELOG does not say how it was found. Now one line on stderr says why, an earned 1 or 2 is kept, and an earned 0 becomes the new exit code 3. Guard: `tests/test_cli_delivery.py::test_a_closed_pipe_is_not_a_traceback_and_keeps_the_earned_code`, `tests/test_cli_delivery.py::test_a_closed_standard_output_is_reported_and_never_exits_0` and `tests/test_cli_delivery.py::test_a_full_device_is_reported_and_never_exits_0`.
- *`critic` on a README with no code said the story was consistent.* A folder holding only a trivial README got exit 0 for a verdict that compared the README with nothing, while an empty folder already exited 2. Now exit 2. Guard: `tests/test_cli_fail_closed.py::test_critic_on_a_readme_with_no_code_says_there_is_nothing_to_check`.
- *The CI workflow had no `permissions:` block,* so its jobs ran with the repository's default token. Guard: `tests/test_release_hygiene.py::test_the_workflow_token_is_read_only_for_every_job`.

**0.3.9** (2026-10-21)
- *`STACK.md` called CNS private.* CNS is public: an unauthenticated request returns 200 and CI installs it without a token. This README never said so. No test held it until this README's test file was added. Guard: `tests/test_readme_ledger.py::test_the_stack_doc_does_not_call_the_public_cns_repository_private`.
- *The C++ gate was described wrongly.* `burnish languages` and the README table said `g++ -std=c++23 -Wall -Wextra -Wpedantic -Werror` or `-Werror` alone; CI runs cmake, and `CMakeLists.txt` sets the flags listed under What works. Guard: `tests/test_docs_in_sync.py::test_the_cpp_warning_flags_the_docs_name_are_the_flags_cmake_sets`.
- *The Rust and C++ toolchains floated.* A new stable Rust or a new `ubuntu-latest` could turn CI red by itself. Rust is now pinned by `exemplars/rust/rust-toolchain.toml` and the C++ job asserts the g++ major version. The first fix was wrong: it asserted cmake 3.28, the real CI run failed because the runner had 3.31.6, and it now asserts the major version only (commit `fab7a97`). Guard: `tests/test_release_hygiene.py::test_the_rust_toolchain_is_one_exact_release_with_the_tools_ci_runs` and `tests/test_release_hygiene.py::test_the_cpp_job_prints_and_asserts_the_compiler_and_cmake_versions_before_building`.

**0.3.6** (2026-10-21)
- *Two pins that could not be installed together.* Warden's pin asked for one CNS commit, while the CNS tag that `main` had just moved to conflicted with it in a single environment. This branch kept the older CNS commit that Warden's pin itself needed, so the install resolved. Later releases moved both pins forward together. No test holds the resolution; the `python` CI job's `pip install -e ".[dev]"` step is what fails if it breaks.

**0.3.5** (2026-10-21)
- *A broken README link was read as "no README".* `critic`, `inspect`, `readme`, `cns` and `finish` treated it that way, so `finish` proposed creating `README.md` over it, and a write through a dangling link creates its target wherever that is. They now exit 2 with "broken symbolic link", and the finisher drops any edit whose path is a link or lies under one. Guard: `tests/test_cli_fail_closed.py::test_a_broken_readme_symlink_makes_every_command_that_reads_or_writes_the_readme_exit_2` and the tests in `tests/test_no_edit_through_a_link.py`.

**0.3.4** (2026-10-21)
- *A dangling `.py` link was skipped in a tree with real files,* and the command exited 0 while `check` exited 2. `readme-critic` on a dangling README link said it found no README. All now exit 2 with the reason. Guard: `tests/test_cli_fail_closed.py::test_a_broken_py_symlink_among_real_files_makes_every_command_exit_2` and `tests/test_cli_fail_closed.py::test_a_broken_readme_symlink_is_named_as_one_by_readme_critic`.

**0.3.2** (2026-10-17)
- *The README's critic sample was output about another repository,* and listed four failures under a headline that said five. It is now regenerated from the real command and a test compares them. Guard: `tests/test_docs_in_sync.py::test_the_readme_sample_is_what_the_readme_critic_says_about_this_repository`.
- *The Rust job was not reproducible.* `Cargo.lock` was in `.gitignore`, and the two GitHub Actions were not pinned to commits. The lock file is committed, CI builds with `--locked`, and the actions are pinned. Guard: `tests/test_release_hygiene.py::test_the_rust_exemplar_lockfile_is_committed_and_ci_builds_with_it_locked` and `tests/test_release_hygiene.py::test_every_action_is_pinned_to_a_full_commit_with_its_tag_in_a_comment`.
- *A broken `.py` link in `check` gave whatever error the read happened to raise.* It now says "broken symbolic link". Guard: `tests/test_cli_fail_closed.py::test_a_broken_symlink_makes_check_exit_2_and_names_the_true_reason`.

**0.3.0** (2026-10-17)
- *Commands said "0 finding(s)" for a path they could not read.* A missing path, a non-folder, a folder with nothing to read or an unreadable file exited 0. They now exit 2. Guard: `tests/test_cli_fail_closed.py`.
- *A README could state a pin, a dependency list or a test count the tree contradicted, and nothing checked it.* The claims critic (now `burnish/verify/drift.py`) was added. Guard: `tests/test_drift.py`.
- *`mypy` and `ruff` found errors* (typing gaps in the package and tests, one unused import) and neither was a gate. Both are fixed and both run in CI. Two narrow, commented `# type: ignore[arg-type]` remain, in `tests/test_stable_and_careful.py` (a test that passes a bare string on purpose) and `tests/test_cli_fail_closed.py` (a wrapper that forwards its arguments unchanged). Guard: the `ruff check .` and `mypy` steps in the `python` job; no other test.
- *A closed output pipe was reported as "cannot read a file".* Fixed in 0.3.0 for that message; the wider pipe problem was still open and was fixed in 0.3.10. No separate test.

**0.2.0** (2026-10-08 in the CHANGELOG; the fixes below landed up to 2026-10-14)
- *The finisher appended template filler to a README that was already well structured* (found by running the loop on CNS, 2026-10-08, commit `0bdfc01`). It now adds only its one marked section and never writes em or en dashes in generated text. Guard: `tests/test_finisher.py::test_no_template_filler_is_written_into_an_existing_readme` and `tests/test_finisher.py::test_generated_text_has_no_em_or_en_dash_and_the_authors_text_is_left_alone`.
- *An empty findings list read as clean* (2026-10-08, commit `c19510d`). The commentary now says which checks never ran. Guard: `tests/test_finisher.py::test_the_commentary_says_when_a_check_never_ran`.
- *The finisher was not a fixed point and wrote outside its own text* (2026-10-09, commit `7fcb4f0`, from a red-team review). A second run proposed more, the critic read its own output, and encodings, byte order marks and line endings were mishandled. It now edits only between its markers and proposes nothing on its own output. Guard: `tests/test_stable_and_careful.py::test_finishing_its_own_output_five_times_changes_nothing`, `tests/test_stable_and_careful.py::test_a_crlf_readme_stays_crlf_and_its_own_lines_are_not_rewritten` and `tests/test_stable_and_careful.py::test_ghost_text_with_a_forged_section_cannot_make_a_line_of_its_own`.
- *The finish could be rejected whole* (2026-10-10, commit `b0963ac`, a second red-team review). It proposed whitespace edits to test files and CI files, which the Judge rejects, and its README section carried phrases Ghost read as new test-count claims. It now never proposes those files, and by default proposes only the README. Guard: `tests/test_second_red_team.py::test_a_protected_file_is_never_proposed_even_for_whitespace`, `tests/test_second_red_team.py::test_warden_would_accept_every_edit_burnish_proposes` and `tests/test_second_red_team.py::test_the_block_does_not_contain_a_phrase_ghost_reads_as_a_test_count_claim`.
- *The README gave a test count that did not match the suite, and stale install text* (2026-10-12, commit `d0432cc`). Corrected then; the count was later removed altogether, because it went stale at the first new test. Guard: `tests/test_self.py::test_burnishes_readme_makes_no_claim_its_tree_contradicts`.
- *Three tests expected a finish to stand after `ACCEPT_UNVERIFIED`* (2026-10-12, commit `c61f8f6`), which Warden v0.10.0 no longer allows: it holds such a run and puts the tree back. The three tests were changed, not the finisher: each now keeps the held result with a grant before checking it, and the assertions on the kept result were left as they were. They are the three tests named under What works.
- *The tidy reformatted answer-key files* (2026-10-14, commit `1ec3ec8`). When the circuit governed a clone of ASSAY, the code tidy reformatted its specimen files, which are deliberately degraded, and only the ASSAY suite's recorded hashes caught it. Burnish now skips fixture, specimen, test-data, golden, snapshot and corpus folders. Guard: `tests/test_second_red_team.py::test_a_vendored_or_generated_directory_is_never_proposed`, which lists those folders.
- *A critic note fed Ghost a new finding.* In Warden's registry (row 4, 2026-10-14), the first run on a scratch repository ended `FINISH_REJECTED` because Ghost's new status-claim detector read Burnish's note about a status claim in the scratch README as a fresh claim, and its ids moved with line numbers. Both were fixed in Ghost, not in Burnish, and the run was repeated. Burnish still quotes such phrases (see "What does not work"). The guard on Burnish's side covers counts only: `tests/test_second_red_team.py::test_the_block_does_not_contain_a_phrase_ghost_reads_as_a_test_count_claim`. No test here covers the status-word case.

## Self-hosting

The whole circuit, as it stood before the owner released Burnish from it (2026-10-29), was run over this repository on 2026-10-22 and 2026-10-23. The counts below are dated records of that run. The record is the CNS repository's `docs/evidence/SELFHOSTING_2026-10-23.md` (on CNS `main`), with the run records beside it, in https://github.com/wking53214/CNS. For Burnish it records two runs, each ending `ACCEPT`: one on commit `cd17eec` (0.3.11) and one on commit `c23ed87` (0.3.12), both with 7 declined-check gaps and 38 Ghost findings standing, none new. The README section the circuit kept was Burnish's own generated section, and nobody reviewed it. The same record shows the first run over SWIZZLE and JUDGE ending `FINISH_REJECTED` because this repository's finisher wrote the suite's pass count into their READMEs, which their own tests forbid; that was fixed in Burnish 0.3.12, and both ended `ACCEPT` on the re-run.

What the record does not mean: an `ACCEPT` here carries 7 gaps, the Ghost checks that are declined by design (`mutate`, `kernel`, `structure`, `tests`, `project`, `secrets` and `correlate`) in that record; as written on 2026-12-09, a run with ghost_tools 1.10.11 declines eight, because that release also lists `ledger` as declined; ghost_tools 1.11.0 (its `main` on 2026-12-10) was not checked for this. It does not mean there are no secrets, no weak tests, no mutation survivors and no structural problems, and the Judge accepted with Ghost findings still standing because it measures only that none are new. The record also does not cover this commit or Warden 0.13.10 (a dated statement: Warden has moved on since).

## Ceilings code cannot fix

- The repository is young. Its history starts on 2026-10-08.
- It has one human maintainer, and most commits were written with an AI assistant (the commit trailers say so).
- It has no known outside users.
- The owner released it from the Horsemen circuit on 2026-10-29 (see the status note under What this is). Nothing in it was removed, and it keeps working on its own.
- Releases are tagged by the owner, not by the code. Check the repository's tags and releases on GitHub for what exists.

## Architecture

```text
criteria.py          the rules, as data
   │
   ├── checks.py          Python rules a program can judge
   ├── readme_critic.py   README rules, in three tiers
   └── critic.py          the critic's commentary on measured facts
                              │
narrative.py  reads the tree  │
files.py      which files are the target's own; finds the README
beautify.py   tidies Python source, behavior-preserving, keeps line endings
marked.py     the markers around the only README text Burnish may write
verify/       claims verification in stages: sentences, identify, evidence, verdict, judge, test counts and absolutes (claims), pins and dependencies (drift), Python versions, platforms, dependency versions, and the census of unread claims
measured.py   reads Warden's facts; a suite that did not run is not a measurement
textsafe.py   makes text from other tools safe to print into a README
readme.py     compiles and finalizes the README
finisher.py   the one proposal Warden asks for, once, after the loop
cns_boundary.py  the read-only CNS seam recommendation (`burnish cns`)
languages.py  what is written and what is enforced, per language (`burnish languages`)
```

Invariants, each enforced by a test:

- No Burnish module writes or deletes a file (`tests/test_independence.py::test_no_burnish_module_opens_a_file_for_writing`, with the limit described under What works).
- No Burnish module counts tests or imports another role (Drafter, Ghost Tools, SWIZZLE, ASSAY). What it says about the suite or about defects, it quotes from the facts Warden hands it.
- No Python or README criterion is marked `IMPLEMENTED` unless it names a check that exists, and nothing is marked `IMPLEMENTED` for Rust or C++23 (`tests/test_docs_in_sync.py::test_a_python_criterion_marked_implemented_has_a_check`, `tests/test_docs_in_sync.py::test_nothing_is_marked_implemented_for_a_language_burnish_does_not_check`). A few criteria (`R5`, `R7`, `R9`) are marked `IMPLEMENTED` with Warden as their owner.
- Burnish passes its own Python checks and its own README critic at the over-the-top tier.
- The criteria table and the documents cannot disagree (`tests/test_docs_in_sync.py::test_every_criterion_is_written_up_in_the_docs`).

The reasoning, the analogy behind the design, and what was rejected are in
[docs/DESIGN.md](docs/DESIGN.md).

## Languages

| Language | Authority | Burnish checks it | Exemplar | Enforced in CI by |
|----------|-----------|----------------------|----------|-------------------|
| Python | [PEP 8](https://peps.python.org/pep-0008/) | **Yes**, eight rules | [exemplars/python](exemplars/python) | `burnish check`, `pytest` |
| Rust | [API Guidelines](https://rust-lang.github.io/api-guidelines/) | **No**, written down only | [exemplars/rust](exemplars/rust) | `cargo fmt`, `clippy -D warnings`, `cargo test` |
| C++23 | [Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines) | **No**, written down only | [exemplars/cpp23](exemplars/cpp23) | `cmake` with `-Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror` (C++23), `ctest` |

Each exemplar is the same small program, durable defect IDs (rule `R9`),
written to its language's rules. All three read one file of test vectors,
[exemplars/vectors.txt](exemplars/vectors.txt), so they cannot quietly disagree.
Guides: [Python](docs/languages/python.md), [Rust](docs/languages/rust.md),
[C++23](docs/languages/cpp23.md). The craft practices that lift code past
correct are in [docs/CRAFT.md](docs/CRAFT.md).

## The README standard

Three tiers, from the sources listed in [docs/README_STANDARD.md](docs/README_STANDARD.md)
and [docs/RESEARCH.md](docs/RESEARCH.md): the **minimum** a reader needs, what makes
a README **strong**, and what makes it **over the top**. The over-the-top tier is
a synthesis, and the standard says so. This README is held to it.

## FAQ

**Does it give a beauty score?** No. A number hides which rule failed. Every
report is a list of named rules.

**Can it fix my code?** Not by itself. Proposing a fix is a Drafter's job (Warden seats one with `--drafter`; it is optional since the claim seat, and it is released from the circuit like Burnish). Burnish, when Warden seats it with `--finisher`, runs once after the loop and proposes a tidy and the final README. Warden, with a human grant and a green suite, decides. Today the tidy removes trailing whitespace and nothing else.

**Why does it check Python but not Rust or C++?** Because only Python has a
checker, and that is the intended shape. Rust and C++23 have written criteria and a
working exemplar, and the language's own tools enforce the exemplar in CI.
`burnish languages` says so. On 2026-11-26 the owner chose to keep it that way
rather than build Rust and C++23 checkers; Clippy, rustfmt and the compiler's
warnings are better at those languages than a new checker here would be.

**Why is the critic so harsh?** Because a critic that praises is a brochure. The
README critic is allowed, and required, to say a README is not good.

**What does it not own?** Writing to a repository, the test gate, the SWIZZLE proof gate and the audit file are Warden's, behind a human grant. Forensic detection of long functions, dead code and duplicates, and counting tests, are ghost_tools'. Proposing fixes is a Drafter's, which is optional (any actor's change can enter through Warden's claim seat). Burnish also does not judge whether prose is clear or an image is good, fetch URLs, tell a dead external link, or score anything.

## Alternatives

Formatters and linters such as ruff, black, clippy and clang-tidy enforce
style on one language and should be used alongside this. READMEs have templates
and spec checkers such as Standard Readme. Burnish differs in two ways: it
keeps the criteria, the languages and the README standard in one place that
checks itself, and it separates the opinion about better code from the
authority to change it.

## Roadmap

Outstanding, in the order a person would likely want them:

1. A first rewrite for names or comments in the finisher, behind Warden's gate.
2. Read the parts of the C++ Core Guidelines the first pass missed, and add their criteria.
3. Not planned: Rust and C++23 checkers. Burnish stays a Python checker with written standards for the other two (the owner's choice, 2026-11-26); this is revisited only if Clippy and the compiler's warnings miss what the written rules ask for.
4. (Superseded by the release of Burnish and Drafter from the circuit on 2026-10-29; kept as history.) Run Warden's loop with Drafter and Burnish in their seats on a real repository and record it in Warden's registry. The loop has run with every seat live on a scratch repository (2026-10-14, `warden tagteam --stack`; under a `code` grant Burnish's tidy and README section were both applied and the run ended `ACCEPT`), and that run is in Warden's `docs/REGISTRY.json`; a real repository is still to do.

## Support

Open an [issue](https://github.com/wking53214/Burnish/issues) for questions
or bugs.

## Contributing

Issues and pull requests are welcome. Run `pytest` and `burnish check .`
first; both must pass, and the README critic must still say the README is over
the top. A change to a criterion changes `burnish/criteria.py` and the page
that describes it in the same pull request, or the docs-in-sync test fails.

## Design analogy

Burnish is a style editor beside a safety inspector. The editor knows what
good writing looks like and marks it up; the inspector decides whether the
building may be changed at all and checks it afterwards. In operational terms,
Burnish reviews and proposes and Warden authorizes, gates and records. The
full table of vibecode, plain language and operational terms is in
[docs/DESIGN.md](docs/DESIGN.md).

## License

Apache-2.0. Copyright 2026 William N. King. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
