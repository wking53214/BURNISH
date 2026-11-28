"""A guard that stops the program does not make a package optional (owner's choice A of 2026-11-28, with its note C).

Found by red-teaming the guard rule: a program that tried to import Warden at start and quit with a friendly message
when it was missing was read as reaching Warden "only behind a guard", so "the tool runs without warden installed"
was SUPPORTED while the program cannot run at all without it. The ruling:

  * a guard still means optional when its handler goes on (a fallback, a message, a return),
  * a guard whose handler stops unconditionally (raise, sys.exit, exit, quit, os._exit) counts as no guard: at start the
    package is needed, so the claim is contradicted; inside a function the route is deferred, so it is not settled,
  * a stop under a condition (re-raise only when the missing module is some other one) does not undo the guard.

Written failing first.
"""

from __future__ import annotations

from pathlib import Path

from burnish.critic import CriticReport, Outcome, PoetryCritic
from burnish.verify.verdict import State

CLAIM = "The tool runs without warden installed."


def _critic(tmp_path: Path, cli: str, readme: str = CLAIM) -> CriticReport:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "demo"\nversion = "1.0.0"\ndependencies = ["cns"]\n'
        '[project.optional-dependencies]\nextra = ["warden"]\n[project.scripts]\ndemo = "demo.cli:run"\n',
        encoding="utf-8")
    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "__init__.py").write_text('"""Demo."""\n', encoding="utf-8")
    (tmp_path / "demo" / "cli.py").write_text(cli, encoding="utf-8")
    (tmp_path / "README.md").write_text(f"# demo\n\nA tool.\n\n{readme}\n", encoding="utf-8")
    return PoetryCritic().critique(tmp_path)


def _states(report: CriticReport) -> list[State]:
    return [r.verdict.state for r in report.claims if r.kind == "requires" and r.verdict is not None]


AT_START = '''"""Cli."""
import sys

import cns

try:
    import warden
except ImportError:
{handler}


def run():
    return 0 if cns else 1
'''

IN_FUNCTION = '''"""Cli."""
import sys

import cns


def run():
    try:
        import warden
    except ImportError:
{handler}
    return 0 if cns and warden else 1
'''


def test_a_guard_that_exits_at_start_means_the_package_is_needed(tmp_path: Path):
    report = _critic(tmp_path, AT_START.format(handler='    sys.exit("demo needs Warden; install it")'))
    assert _states(report) == [State.EVIDENCE_CONTRADICTS]
    assert report.outcome is Outcome.FAIL


def test_every_unconditional_stop_counts(tmp_path: Path):
    for n, handler in enumerate(("    raise", '    raise SystemExit("needs Warden")', "    exit(1)", "    quit()",
                                 "    import os\n    os._exit(2)", '    print("needs Warden")\n    sys.exit(2)')):
        (tmp_path / str(n)).mkdir()
        report = _critic(tmp_path / str(n), AT_START.format(handler=handler))
        assert _states(report) == [State.EVIDENCE_CONTRADICTS], handler


def test_a_guard_that_exits_inside_a_function_is_not_settled(tmp_path: Path):
    report = _critic(tmp_path, IN_FUNCTION.format(handler='        sys.exit("demo needs Warden")'))
    assert _states(report) == [State.EVIDENCE_INSUFFICIENT]
    assert report.outcome is Outcome.INCOMPLETE


def test_a_guard_that_goes_on_still_means_optional(tmp_path: Path):
    for n, handler in enumerate(("    warden = None", '    print("no Warden; finish is off", file=sys.stderr)\n'
                                                    "    warden = None")):
        (tmp_path / str(n)).mkdir()
        assert _states(_critic(tmp_path / str(n), AT_START.format(handler=handler))) == [State.EVIDENCE_SUPPORTS]


def test_a_stop_under_a_condition_does_not_undo_the_guard(tmp_path: Path):
    """Burnish's own pattern: re-raise only when the missing module is some other one."""
    handler = ('        if (error.name or "").split(".")[0] != "warden":\n            raise\n'
               '        print("needs Warden")\n        return 2')
    cli = IN_FUNCTION.replace("except ImportError:", "except ImportError as error:").format(handler=handler)
    assert _states(_critic(tmp_path, cli)) == [State.EVIDENCE_SUPPORTS]


def test_a_return_from_the_handler_is_going_on(tmp_path: Path):
    """trap-14's shape: the command that needs Warden says so and returns 2; the program itself goes on."""
    assert _states(_critic(tmp_path, IN_FUNCTION.format(handler="        return 2"))) == [State.EVIDENCE_SUPPORTS]
