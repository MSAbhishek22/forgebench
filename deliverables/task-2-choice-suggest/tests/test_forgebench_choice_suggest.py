"""Hidden tests: Choice invalid-value suggestions."""
import click
from click.testing import CliRunner


def run(cli, args):
    return CliRunner().invoke(cli, args)


def make_option_cli():
    @click.command()
    @click.option("--fruit", type=click.Choice(["apple", "banana", "cherry"]))
    def cli(fruit):
        click.echo(fruit)

    return cli


def test_suggests_single_close_match():
    result = run(make_option_cli(), ["--fruit", "aple"])
    assert result.exit_code == 2, result.output
    assert "Did you mean 'apple'?" in result.output


def test_suggests_other_close_match():
    result = run(make_option_cli(), ["--fruit", "banan"])
    assert result.exit_code == 2, result.output
    assert "Did you mean 'banana'?" in result.output


def test_suggests_for_argument():
    @click.command()
    @click.argument("action", type=click.Choice(["start", "stop", "pause"]))
    def cli(action):
        click.echo(action)

    result = run(cli, ["strat"])
    assert result.exit_code == 2, result.output
    assert "Did you mean 'start'?" in result.output


def test_multiple_suggestions_listed():
    @click.command()
    @click.option("--mode", type=click.Choice(["read", "real", "bread"]))
    def cli(mode):
        click.echo(mode)

    result = run(cli, ["--mode", "rea"])
    assert result.exit_code == 2, result.output
    assert "Did you mean one of:" in result.output
    assert "'read'" in result.output
    assert "'real'" in result.output


def test_no_suggestion_for_distant_value():
    result = run(make_option_cli(), ["--fruit", "xylophone"])
    assert result.exit_code == 2, result.output
    assert "Did you mean" not in result.output


def test_valid_choice_unaffected():
    result = run(make_option_cli(), ["--fruit", "apple"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "apple"
