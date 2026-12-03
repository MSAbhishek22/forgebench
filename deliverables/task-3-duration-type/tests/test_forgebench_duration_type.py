"""Hidden tests: click.Duration parameter type."""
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
