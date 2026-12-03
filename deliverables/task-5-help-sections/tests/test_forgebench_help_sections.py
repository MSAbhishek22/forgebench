"""Hidden tests: group help sections."""
import click
from click.testing import CliRunner


def make_group():
    @click.group()
    def cli():
        pass

    @cli.command()
    def plain():
        """Plain command."""

    @cli.command(help_section="Admin")
    def restart():
        """Restart the service."""

    @cli.command(help_section="Admin")
    def backup():
        """Back up the data."""

    @cli.command(help_section="Reports")
    def summary():
        """Show a summary."""

    return cli


def help_output(cli):
    result = CliRunner().invoke(cli, ["--help"])
    assert result.exit_code == 0, result.output
    return result.output


def test_sections_group_commands():
    out = help_output(make_group())
    i_commands = out.index("Commands")
    i_plain = out.index("plain")
    i_admin = out.index("Admin")
    i_restart = out.index("restart")
    i_backup = out.index("backup")
    i_reports = out.index("Reports")
    i_summary = out.index("summary")
    assert i_commands < i_plain < i_admin
    assert i_admin < i_backup < i_restart < i_reports
    assert i_reports < i_summary


def test_default_section_comes_first():
    out = help_output(make_group())
    assert out.index("Commands") < out.index("Admin") < out.index("Reports")


def test_section_headings_appear_once():
    out = help_output(make_group())
    assert out.count("Admin") == 1
    assert out.count("Reports") == 1


def test_no_sections_output_unchanged():
    @click.group()
    def cli():
        pass

    @cli.command()
    def alpha():
        """Alpha command."""

    @cli.command()
    def beta():
        """Beta command."""

    out = help_output(cli)
    assert "Commands" in out
    assert out.index("alpha") < out.index("beta")
    assert "Admin" not in out


def test_sectioned_command_still_invokes():
    @click.group()
    def cli():
        pass

    @cli.command(help_section="Admin")
    def restart():
        click.echo("restarted")

    result = CliRunner().invoke(cli, ["restart"])
    assert result.exit_code == 0, result.output
    assert result.output.strip() == "restarted"
