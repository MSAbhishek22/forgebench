"""Task 4 — command aliases for Groups (command-resolution subsystem).

Feature: ``@group.command(aliases=["ls"])`` registers extra names
that resolve to the same command. Aliases invoke the command but are
not listed in help; the canonical name always wins on a collision.
"""
from .common import task

INSTRUCTION = """# Let group commands have aliases

You are working in **pallets/click** (starting commit
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, the 8.5.1 release).
A command in a `click.Group` can only be invoked by its one
registered name. Add command aliases.

## Requirements

- `Command.__init__` accepts a new keyword `aliases` — an iterable
  of additional names for the command — stored on the command as a
  tuple (empty when not given). It must work through the usual
  decorators, e.g. `@group.command(aliases=["ls", "dir"])`.
- `Group.get_command` resolves a name in this order: first the
  registered (canonical) names, then the aliases of the registered
  commands. An alias returns the same command object as the
  canonical name. A canonical name always wins if an alias collides
  with it.
- Aliases are invocation-only: `Group.list_commands` (and therefore
  `--help` output and shell completion) lists canonical names only,
  each exactly once.
- Unknown names behave exactly as today (no-such-command error,
  exit code 2).

## Rules

- The existing test suite must keep passing unchanged.
- No new dependencies.
- Hidden tests will invoke commands by alias and by canonical name,
  check the help listing, and check that unknown names still fail.
"""

_SIG_OLD = """        no_args_is_help: bool = False,
        hidden: bool = False,
        deprecated: bool | str = False,
    ) -> None:"""
_SIG_NEW = """        no_args_is_help: bool = False,
        hidden: bool = False,
        deprecated: bool | str = False,
        aliases: cabc.Iterable[str] | None = None,
    ) -> None:"""

_ATTR_OLD = """        self.hidden = hidden
        self.deprecated = deprecated
"""
_ATTR_NEW = """        self.hidden = hidden
        self.deprecated = deprecated
        #: Additional names this command can be invoked by when it is
        #: registered on a group. Aliases are never listed in help.
        self.aliases = tuple(aliases) if aliases is not None else ()
"""

_GET_OLD = """    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
        \"\"\"Given a context and a command name, this returns a :class:`Command`
        object if it exists or returns ``None``.
        \"\"\"
        return self.commands.get(cmd_name)
"""
_GET_NEW = """    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
        \"\"\"Given a context and a command name, this returns a :class:`Command`
        object if it exists or returns ``None``.
        \"\"\"
        cmd = self.commands.get(cmd_name)

        if cmd is not None:
            return cmd

        for command in self.commands.values():
            if cmd_name in command.aliases:
                return command

        return None
"""

EDITS = [
    ("src/click/core.py", _SIG_OLD, _SIG_NEW),
    ("src/click/core.py", _ATTR_OLD, _ATTR_NEW),
    ("src/click/core.py", _GET_OLD, _GET_NEW),
]

TEST_SRC = '''"""Hidden tests: group command aliases."""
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
    assert "\\n  ls " not in result.output
    assert "\\n  dir " not in result.output


def test_list_commands_canonical_only():
    cli = make_group()
    ctx = click.Context(cli)
    assert cli.list_commands(ctx) == ["list-items", "status"]


def test_unknown_command_still_errors():
    result = run(["nope"])
    assert result.exit_code == 2, result.output
'''

_F = "tests/test_forgebench_command_aliases.py"
FAIL_TO_PASS = [
    "%s::test_invoke_via_first_alias" % _F,
    "%s::test_invoke_via_second_alias" % _F,
    "%s::test_alias_resolves_to_same_command" % _F,
    "%s::test_aliases_not_listed_in_help" % _F,
    "%s::test_list_commands_canonical_only" % _F,
]
PASS_TO_PASS = [
    "tests/test_commands.py::test_other_command_invoke",
    "tests/test_commands.py::test_other_command_forward",
    "tests/test_commands.py::test_command_no_args_is_help",
]

MUTANTS = [
    {
        "name": "alias-resolution-removed",
        "rule": "an alias must resolve to its command",
        "edits": [("src/click/core.py",
                   "            if cmd_name in command.aliases:",
                   "            if False:")],
    },
    {
        "name": "aliases-dropped-at-construction",
        "rule": "aliases passed to a command must be stored on it",
        "edits": [("src/click/core.py",
                   "self.aliases = tuple(aliases) if aliases is not None else ()",
                   "self.aliases = ()")],
    },
    {
        "name": "alias-matched-as-substring-of-name",
        "rule": "only an exact alias match may resolve, not a substring of the canonical name",
        "edits": [("src/click/core.py",
                   "            if cmd_name in command.aliases:",
                   "            if cmd_name in command.name:")],
    },
]

DEF = task(
    number=4, slug="command-aliases",
    title="Let group commands have aliases",
    instruction=INSTRUCTION, edits=EDITS, test_src=TEST_SRC,
    fail_to_pass=FAIL_TO_PASS, pass_to_pass=PASS_TO_PASS,
    mutants=MUTANTS)
