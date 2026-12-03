"""Task 5 — help sections for group commands (help-formatting
subsystem).

Feature: ``@group.command(help_section="Admin")`` files the command
under a named heading in the group's ``--help``. Commands without a
section stay under "Commands", which always comes first; when no
command uses a section, help output is exactly what it is today.
"""
from .common import task

INSTRUCTION = """# Group a group's commands under help sections

You are working in **pallets/click** (starting commit
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, the 8.5.1 release).
In a large `click.Group`, `--help` shows one flat "Commands" list.
Add optional help sections so related commands can be filed under
their own headings.

## Requirements

- `Command.__init__` accepts a new keyword `help_section` — a string
  naming the help section the command belongs to, or `None` (the
  default). It must work through the usual decorators, e.g.
  `@group.command(help_section="Admin")`.
- `Group.format_commands` renders the visible (non-hidden) commands
  grouped by section:
  - commands with no section appear under the existing `Commands`
    heading, which is always rendered first;
  - each distinct named section appears once, as its own help
    section with that name as the heading, in the order the
    sections first appear among the listed commands;
  - within a section, commands keep the order of
    `Group.list_commands`;
  - hidden commands are still excluded, and invoking commands is
    unaffected.
- When no command in the group uses a section, the rendered help is
  exactly what it is today (a single `Commands` section).

## Rules

- The existing test suite must keep passing unchanged (it asserts
  exact help output for sectionless groups).
- No new dependencies.
- Hidden tests will render `--help` for grouped and ungrouped
  commands and check headings, membership, and order.
"""

_SIG_OLD = """        no_args_is_help: bool = False,
        hidden: bool = False,
        deprecated: bool | str = False,
    ) -> None:"""
_SIG_NEW = """        no_args_is_help: bool = False,
        hidden: bool = False,
        deprecated: bool | str = False,
        help_section: str | None = None,
    ) -> None:"""

_ATTR_OLD = """        self.hidden = hidden
        self.deprecated = deprecated
"""
_ATTR_NEW = """        self.hidden = hidden
        self.deprecated = deprecated
        #: Name of the help section this command is listed under in a
        #: group's help, or ``None`` for the default "Commands" section.
        self.help_section = help_section
"""

_FMT_OLD = """        # allow for 3 times the default spacing
        if len(commands):
            limit = formatter.width - 6 - max(len(cmd[0]) for cmd in commands)

            rows = []
            for subcommand, cmd in commands:
                help = cmd.get_short_help_str(limit)
                rows.append((subcommand, help))

            if rows:
                with formatter.section(_("Commands")):
                    formatter.write_dl(rows)
"""
_FMT_NEW = """        # allow for 3 times the default spacing
        if len(commands):
            limit = formatter.width - 6 - max(len(cmd[0]) for cmd in commands)

            sections: list[tuple[str, list[tuple[str, str]]]] = []
            section_index: dict[str, int] = {}

            for subcommand, cmd in commands:
                title = cmd.help_section or _("Commands")
                help = cmd.get_short_help_str(limit)

                if title not in section_index:
                    section_index[title] = len(sections)
                    sections.append((title, []))

                sections[section_index[title]][1].append((subcommand, help))

            # The default "Commands" section always comes first; the
            # named sections keep their first-appearance order.
            sections.sort(key=lambda item: item[0] != _("Commands"))

            for title, rows in sections:
                if rows:
                    with formatter.section(title):
                        formatter.write_dl(rows)
"""

EDITS = [
    ("src/click/core.py", _SIG_OLD, _SIG_NEW),
    ("src/click/core.py", _ATTR_OLD, _ATTR_NEW),
    ("src/click/core.py", _FMT_OLD, _FMT_NEW),
]

TEST_SRC = '''"""Hidden tests: group help sections."""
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
'''

_F = "tests/test_forgebench_help_sections.py"
FAIL_TO_PASS = [
    "%s::test_sections_group_commands" % _F,
    "%s::test_default_section_comes_first" % _F,
    "%s::test_section_headings_appear_once" % _F,
]
PASS_TO_PASS = [
    "tests/test_commands.py::test_other_command_invoke",
    "tests/test_commands.py::test_command_no_args_is_help",
]

MUTANTS = [
    {
        "name": "sections-collapsed-to-default",
        "rule": "a command's help_section must decide where it is listed",
        "edits": [("src/click/core.py",
                   '                title = cmd.help_section or _("Commands")',
                   '                title = _("Commands")')],
    },
    {
        "name": "default-section-sorted-last",
        "rule": "the default Commands section must render first",
        "edits": [("src/click/core.py",
                   '            sections.sort(key=lambda item: item[0] != _("Commands"))',
                   '            sections.sort(key=lambda item: item[0] == _("Commands"))')],
    },
    {
        "name": "every-section-titled-commands",
        "rule": "a named section must be headed by its own name",
        "edits": [("src/click/core.py",
                   "                    with formatter.section(title):",
                   '                    with formatter.section(_("Commands")):')],
    },
]

DEF = task(
    number=5, slug="help-sections",
    title="Group a group's commands under help sections",
    instruction=INSTRUCTION, edits=EDITS, test_src=TEST_SRC,
    fail_to_pass=FAIL_TO_PASS, pass_to_pass=PASS_TO_PASS,
    mutants=MUTANTS)
