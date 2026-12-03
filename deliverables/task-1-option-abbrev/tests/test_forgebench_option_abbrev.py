"""Hidden tests: unambiguous long-option prefixes."""
import click
from click.testing import CliRunner


def make_cli():
    @click.command(context_settings={"allow_option_abbrev": True})
    @click.option("--color", default="red")
    @click.option("--count", default=0, type=int)
    @click.option("--verbose", is_flag=True)
    def cli(color, count, verbose):
        click.echo("%s|%s|%s" % (color, count, verbose))

    return cli


def run(cli, args):
    return CliRunner().invoke(cli, args)


def test_prefix_value_option():
    result = run(make_cli(), ["--col", "blue"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "blue|0|False"


def test_prefix_with_equals():
    result = run(make_cli(), ["--col=green"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "green|0|False"


def test_prefix_int_option():
    result = run(make_cli(), ["--cou", "3"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "red|3|False"


def test_prefix_flag():
    result = run(make_cli(), ["--verb"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "red|0|True"


def test_ambiguous_prefix_errors_and_names_candidates():
    result = run(make_cli(), ["--co", "x"])
    assert result.exit_code == 2, result.output
    assert "ambiguous" in result.output
    assert "--color" in result.output
    assert "--count" in result.output


def test_exact_match_still_works():
    result = run(make_cli(), ["--color", "blue", "--verbose"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "blue|0|True"


def test_unknown_prefix_still_errors():
    result = run(make_cli(), ["--zzz"])
    assert result.exit_code == 2, result.output


def test_abbrev_off_by_default():
    @click.command()
    @click.option("--color", default="red")
    def plain(color):
        click.echo(color)

    result = run(plain, ["--col", "blue"])
    assert result.exit_code == 2, result.output
