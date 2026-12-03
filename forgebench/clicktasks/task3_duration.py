"""Task 3 — a new ``click.Duration`` parameter type (types subsystem).

Feature: parse duration strings ("1h30m", "45s", "2d", "500ms", or a
bare number of seconds) into ``datetime.timedelta``. Exported both as
the ``Duration`` class and the ``DURATION`` singleton, like the other
parameter types.
"""
from .common import task

INSTRUCTION = """# Add a Duration parameter type

You are working in **pallets/click** (starting commit
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, the 8.5.1 release).
Click has parameter types for dates, numbers, paths and files, but
nothing for durations. Add one.

## Requirements

- Add a parameter type class `Duration` in `click.types`, exported
  from the top-level `click` package both as the class (`Duration`)
  and as a singleton instance (`DURATION`), following the pattern of
  the existing types. Its type name is `duration`.
- `convert` accepts:
  - a `datetime.timedelta` — returned unchanged;
  - an `int`/`float` — that many seconds;
  - a string of one or more `<number><unit>` components, optionally
    separated by whitespace, where the number may be fractional and
    the unit is one of `w` (weeks), `d` (days), `h` (hours),
    `m` (minutes), `s` (seconds), `ms` (milliseconds). A component
    without a unit is a number of seconds. Examples: `"90s"`,
    `"1h30m"`, `"2d"`, `"1w"`, `"500ms"`, `"45"`, `"1.5h"`.
  - The result is always a `datetime.timedelta` equal to the sum of
    the components.
- Anything else (unknown unit, trailing garbage, empty string) is
  rejected through the normal parameter failure path with the
  message `'<value>' is not a valid duration.` (exit code 2 when it
  comes from the command line).

## Rules

- The existing test suite must keep passing unchanged.
- Standard library only; no new dependencies.
- Hidden tests will convert values through real command invocations
  and by calling the type directly.
"""

_IMPORT_DT_OLD = """from datetime import datetime
"""
_IMPORT_DT_NEW = """from datetime import datetime
from datetime import timedelta
"""

_IMPORT_RE_OLD = """import os
import stat
"""
_IMPORT_RE_NEW = """import os
import re
import stat
"""

_CLASS_ANCHOR_OLD = """class _NumberParamTypeBase(
"""
_CLASS_NEW = '''class Duration(ParamType[timedelta]):
    """A duration parameter type. Parses strings made of number+unit
    components such as ``"1h30m"``, ``"45s"``, ``"2d"`` or ``"500ms"``
    into a :class:`datetime.timedelta`. A bare number is a number of
    seconds. Units: ``w`` (weeks), ``d`` (days), ``h`` (hours),
    ``m`` (minutes), ``s`` (seconds), ``ms`` (milliseconds).

    .. versionadded:: 8.6
    """

    name = "duration"

    _part_re = re.compile(r"(\\d+(?:\\.\\d+)?)\\s*(ms|w|d|h|m|s)?")
    _unit_seconds = {
        "w": 7 * 24 * 60 * 60.0,
        "d": 24 * 60 * 60.0,
        "h": 60 * 60.0,
        "m": 60.0,
        "s": 1.0,
        "ms": 0.001,
    }

    def convert(
        self, value: t.Any, param: Parameter | None, ctx: Context | None
    ) -> timedelta:
        if isinstance(value, timedelta):
            return value

        if isinstance(value, (int, float)):
            return timedelta(seconds=value)

        rest = str(value).strip()
        total_seconds = 0.0
        parts = 0

        while rest:
            match = self._part_re.match(rest)

            if match is None:
                self.fail(
                    _("{value!r} is not a valid duration.").format(value=value),
                    param=param,
                    ctx=ctx,
                )

            number, unit = match.groups()
            total_seconds += float(number) * self._unit_seconds[unit or "s"]
            parts += 1
            rest = rest[match.end() :].strip()

        if parts == 0:
            self.fail(
                _("{value!r} is not a valid duration.").format(value=value),
                param=param,
                ctx=ctx,
            )

        return timedelta(seconds=total_seconds)

    def __repr__(self) -> str:
        return "Duration()"


class _NumberParamTypeBase(
'''

_CONST_OLD = """#: A UUID parameter.
UUID: t.Final[UUIDParameterType] = UUIDParameterType()
"""
_CONST_NEW = """#: A UUID parameter.
UUID: t.Final[UUIDParameterType] = UUIDParameterType()

#: A duration parameter, parsed into a :class:`datetime.timedelta`.
DURATION: t.Final[Duration] = Duration()
"""

_INIT_OLD = """from .types import DateTime as DateTime
"""
_INIT_NEW = """from .types import DateTime as DateTime
from .types import DURATION as DURATION
from .types import Duration as Duration
"""

EDITS = [
    ("src/click/types.py", _IMPORT_DT_OLD, _IMPORT_DT_NEW),
    ("src/click/types.py", _IMPORT_RE_OLD, _IMPORT_RE_NEW),
    ("src/click/types.py", _CLASS_ANCHOR_OLD, _CLASS_NEW),
    ("src/click/types.py", _CONST_OLD, _CONST_NEW),
    ("src/click/__init__.py", _INIT_OLD, _INIT_NEW),
]

TEST_SRC = '''"""Hidden tests: click.Duration parameter type."""
from datetime import timedelta

import click
from click.testing import CliRunner


def make_cli():
    @click.command()
    @click.option("--wait", type=click.DURATION)
    def cli(wait):
        click.echo("%s" % (wait.total_seconds() if wait is not None else None))

    return cli


def run(args):
    return CliRunner().invoke(make_cli(), args)


def test_compound_hours_minutes():
    result = run(["--wait", "1h30m"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "5400.0"


def test_days_and_weeks():
    assert run(["--wait", "2d"]).output.strip() == "172800.0"
    assert run(["--wait", "1w"]).output.strip() == "604800.0"


def test_milliseconds():
    result = run(["--wait", "500ms"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "0.5"


def test_plain_number_is_seconds():
    result = run(["--wait", "45"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "45.0"


def test_fractional_hours():
    result = run(["--wait", "1.5h"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "5400.0"


def test_seconds_unit():
    result = run(["--wait", "90s"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "90.0"


def test_invalid_unit_rejected():
    result = run(["--wait", "1x"])
    assert result.exit_code == 2, result.output
    assert "not a valid duration" in result.output


def test_garbage_rejected():
    result = run(["--wait", "abc"])
    assert result.exit_code == 2, result.output
    assert "not a valid duration" in result.output


def test_convert_direct():
    assert click.DURATION.convert("2m", None, None) == timedelta(seconds=120)
    assert click.DURATION.convert(30, None, None) == timedelta(seconds=30)
    assert click.DURATION.convert(timedelta(seconds=5), None, None) == timedelta(
        seconds=5
    )


def test_exported_class():
    assert isinstance(click.DURATION, click.Duration)
    assert isinstance(click.DURATION, click.ParamType)
    assert click.DURATION.name == "duration"
'''

_F = "tests/test_forgebench_duration_type.py"
FAIL_TO_PASS = [
    "%s::test_compound_hours_minutes" % _F,
    "%s::test_days_and_weeks" % _F,
    "%s::test_milliseconds" % _F,
    "%s::test_plain_number_is_seconds" % _F,
    "%s::test_fractional_hours" % _F,
    "%s::test_seconds_unit" % _F,
    "%s::test_invalid_unit_rejected" % _F,
    "%s::test_garbage_rejected" % _F,
    "%s::test_convert_direct" % _F,
    "%s::test_exported_class" % _F,
]
PASS_TO_PASS = [
    "tests/test_types/test_Choice.py::test_choice_get_invalid_choice_message",
    "tests/test_types/test_convert_type.py::test_type_inferred_from_nested_sequence_default",
    "tests/test_options.py::test_prefixes",
]

MUTANTS = [
    {
        "name": "minutes-counted-as-seconds",
        "rule": "the m unit must scale by 60 seconds",
        "edits": [("src/click/types.py",
                   '        "m": 60.0,',
                   '        "m": 1.0,')],
    },
    {
        "name": "milliseconds-counted-as-seconds",
        "rule": "the ms unit must scale by 0.001 seconds",
        "edits": [("src/click/types.py",
                   '        "ms": 0.001,',
                   '        "ms": 1.0,')],
    },
    {
        "name": "bare-number-counted-as-minutes",
        "rule": "a component without a unit is a number of seconds",
        "edits": [("src/click/types.py",
                   'self._unit_seconds[unit or "s"]',
                   'self._unit_seconds[unit or "m"]')],
    },
]

DEF = task(
    number=3, slug="duration-type",
    title="Add a Duration parameter type",
    instruction=INSTRUCTION, edits=EDITS, test_src=TEST_SRC,
    fail_to_pass=FAIL_TO_PASS, pass_to_pass=PASS_TO_PASS,
    mutants=MUTANTS)
