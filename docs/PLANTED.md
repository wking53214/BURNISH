# The planted-defect collection

Item 34 of the [remediation plan](REMEDIATION_PLAN_v2.md). A fixed yardstick for the claims critic: small repositories with
defects planted on purpose, and an answer key that says where each defect is. Item 13 (better claim reading) is measured
against it.

## What is in it

Each file in `tests/planted/` is one small repository written out as text: a README, a `pyproject.toml` and a package. The
test unpacks it into a scratch folder, so the planted defects never trip Burnish's own checks on this repository. There are
three groups:

- **catch:** plain defects the critic should catch: a wrong test count, a wrong pin, a "no dependencies" claim the code
  contradicts, an unbacked absolute such as "production ready", a `pyproject.toml` that cannot be parsed.
- **trap:** honest sentences that look like defects: denials, goals, history, quotations, another thing's count, true
  claims. A trap plants no defect, so anything the critic flags in one is a false alarm.
- **hard:** defects and traps where claim reading is hard: tables, headings, blockquotes, and negative or wishful words in
  sentences that still make a claim.

Burnish counts no tests, so each key also gives the suite result a run measured, and the critic judges test counts against
that, as it would against Warden's result.

## How it is scored

A flag is a row of the critic's report that is not supported, identified by its file, line and kind. For each repository:

- a **catch** is a defect in the key that the critic flags with the right kind,
- a **miss** is a defect in the key that the critic does not flag,
- a **false alarm** is a flag the key does not list as a defect.

A line flagged twice counts once. The critic reports one complaint once: the same wrong number said on two lines, or the
same missing dependency behind two sentences, is one row on one of those lines. So each planted repository states each
complaint once, and every planted line is scored on its own.

## The ratchet

The key records today's result as well as the truth: a defect not caught yet is marked `missed`, and a flag on a line with
no defect is listed as `false-alarm`. `tests/test_planted.py` fails when the result differs from the key in either
direction:

- **worse** (a catch lost, a new false alarm): a regression to fix,
- **better** (a miss now caught, a false alarm gone): write it into the key and update the table below in the same change,
  so the improvement is on the record.

## Today's result

The test checks that this table matches the key.

| Group | Repositories | Catches | Misses | False alarms |
|---|---|---|---|---|
| catch | 15 | 18 | 0 | 0 |
| trap | 18 | 0 | 0 | 0 |
| hard | 18 | 28 | 1 | 0 |
| total | 51 | 46 | 1 | 0 |

## History

- **0.5.2:** 30 repositories; 17 catches, 10 misses and 3 false alarms, all the misses in the hard group. It missed a count
  in a table cell; claims after "not just ... but", "not small:", "No one disputes it:", "Without exception,", "If you clone
  it,", "As of today," and "was rewritten; it now has"; and "depends on nothing" and "Dependencies: none". It flagged
  "production ready" inside quotation marks (twice) and a count that belongs to one module.
- **0.5.3 (item 13):** all ten caught and all three false alarms gone. Three hard repositories held two sentences that make
  the same complaint, which the critic reports once; one was split in two and two had a number changed, so each line is
  scored alone. Two traps were added to check that the new reading does not go too far: real denials, wishes and history
  next to the phrases it now reads as claims, history after a colon, an old quoted motto, and one package's count.
- **0.5.4:** one hard repository added from the first outside run (`docs/VALIDATION.md`): "100% test coverage", an
  absolute with a word inside it, which the critic misses. Recorded as a miss.
- **0.5.5:** one trap added: a promotional README with an install line and no admitted limits. The brochure rule no
  longer makes the critic FAIL (the owner's choice), and the trap holds that it raises no flag.
- **0.5.6:** "100% test coverage" is now read (the critic accepts test, code, line, branch or statement between
  "100%" and "coverage"), so the miss from the outside run is caught.
- **0.5.13 (Campaign 2, claims verification):** nine repositories added, none of the 35 before changed. Two catch cases
  for a new claim kind, `requires` (a claim that the program needs, or runs without, a package): the false negative this
  campaign started from (Burnish 0.5.11's README said every command imports Warden and stops without it, and the critic
  passed it) rebuilt, and a "runs without" claim the startup imports contradict. One hard case where the reading cannot
  settle a requirement claim (an unguarded import inside a function, an import by name), which must stay not settled,
  never contradicted. Three hard cases for misreadings found by probing the 0.5.12 critic: true dependency sentences it
  called contradicted ("besides CNS", "Apart from CNS, ...", "not dependency-free"), test counts dated after the number,
  and absolutes written other ways ("100 % coverage", "100% secure", "fully tested", and a phrase in single quotation
  marks). Three traps for the new kind: true requirement sentences; requirement sentences that are history, a rule, a
  quotation or reported speech; and a sentence whose subject is a pronoun pointing back at one command (found when Burnish read its own
  README). Each was written and failing before the change that makes it pass. These entries were written by the same
  reviewer who changed the critic, so they await independent verification, as the ratchet rule asks.
- **0.5.15 (Campaign 2 part 3, Python version claims):** three repositories added, none of the 44 before changed. One
  catch: "works on Python 3.9 or newer" where requires-python is ">=3.11" (the probe that started this part). One hard
  case: "Python 3.11+" with requires-python capped below 3.13 (contradicted), "tested on" a version CI does not list and
  one CI lists unquoted (3.10, which YAML reads as 3.1), a denial pip does not settle, and a table cell that names a
  version pip refuses. The table cell is recorded as a miss: the reader does not take table cells. One trap: true claims
  (a minimum and a CI list, a denial, a range) next to a record of what was not run, history, a wish, reported speech, a
  major version alone and another program's version. Written by the reviewer who changed the critic, so they await
  independent verification, as the ratchet rule asks.
- **2026-11-28 (independent review, no version change):** the twelve entries added in 0.5.13 and 0.5.15 (catch-11 to
  catch-13, hard-13 to hard-17, trap-14 to trap-17) were reviewed by a reviewer that did not write them, read only the
  case files, saw no critic code and ran nothing, checking each answer against its README text. It agreed with all 13
  keyed defects and found no missing one, so the key is unchanged. It found four cases that needed fixing as cases:
  trap-16's README sentence was false about its code (the demo had no `finish` command; it now has a guarded one that
  says Warden is missing and exits 2), and hard-15, trap-15 and trap-17 gave the project version 0.1.0 while their
  history named later versions (now 1.0.0). It re-checked those four and confirmed them. The score did not move. The
  reviewer is an AI model of the same kind as the one that wrote the cases, and the no-access rule was held by
  instruction, not enforced; this clears the ratchet rule, not the Campaign 5 human review. Two notes were left open:
  hard-14 and hard-15 hold no defect, so they act as traps, and the rules do not say how an import both inside a
  function and behind an ImportError guard is read (it matters to trap-14 and trap-16).
- **0.5.17 (red team of the guard rule):** one catch repository added, none before changed: the README says the tool
  runs without Warden, while the command line imports Warden at start and quits with a message when it is missing. The
  critic passed it before 0.5.17. Written by the reviewer who changed the critic, so it awaits independent verification,
  as the ratchet rule asks.
- **0.5.19 (Campaign 2 part 4, platform claims):** three repositories added, none of the 48 before changed (none named a
  system). One catch: a README that says it runs on Linux, macOS and Windows and that Windows is not supported (the
  owner's choice A: both lines are contradicted). One hard case: platform claims CI cannot back (a Windows job that runs
  only under a condition, a self-hosted macOS runner, a Linux job that builds Rust and never runs the project), each not
  settled, never false. One trap: Burnish's own pair (CI runs on Windows; one command does not), a true claim with a
  denial, another project, history, a pronoun, a question, a condition and a scoped claim. Written by the reviewer who
  changed the critic, so they await independent verification, as the ratchet rule asks.

A score here does not mean the critic reads every README right. Every sentence in the collection was written by this
project, and the two newest traps were written after the reader was changed.

## What this does not show

- How the critic does on real repositories. The collection is small and written by the same project; outside validation
  is items 32, 33 and 35 of the plan.
- Anything about `burnish check` or `burnish readme-critic`. Only the claims critic is scored.
