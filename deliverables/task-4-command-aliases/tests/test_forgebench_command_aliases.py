"""Hidden tests: group command aliases."""
import click
from click.testing import CliRunner


def make_group():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["ls", "dir"])
    def list_items():
        click.echo("listing")

    @cli.command()
    def status():
        click.echo("ok")

    return cli


def run(args):
    return CliRunner().invoke(make_group(), args)


def test_invoke_via_first_alias():
    result = run(["ls"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "listing"


def test_invoke_via_second_alias():
    result = run(["dir"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "listing"


def test_invoke_canonical_name():
    result = run(["list-items"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "listing"


def test_alias_resolves_to_same_command():
    cli = make_group()
    ctx = click.Context(cli)
    assert cli.get_command(ctx, "ls") is cli.get_command(ctx, "list-items")
    assert cli.get_command(ctx, "dir") is cli.get_command(ctx, "list-items")


def test_aliases_not_listed_in_help():
    result = run(["--help"])
    assert result.exit_code == 0, result.output
    assert result.output.count("list-items") == 1
    assert "\n  ls " not in result.output
    assert "\n  dir " not in result.output


def test_list_commands_canonical_only():
    cli = make_group()
    ctx = click.Context(cli)
    assert cli.list_commands(ctx) == ["list-items", "status"]


def test_unknown_command_still_errors():
    result = run(["nope"])
    assert result.exit_code == 2, result.output
