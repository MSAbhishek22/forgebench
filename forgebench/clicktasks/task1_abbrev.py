"""Task 1 — unambiguous long-option prefixes (parser subsystem).

Feature: a new Context setting ``allow_option_abbrev``. When enabled,
a long option may be typed as any prefix that matches exactly one
long option of the command (``--col`` for ``--color``). An ambiguous
prefix is a usage error naming every candidate; an exact match always
wins; with the setting off (the default) nothing changes.
"""
from .common import task

INSTRUCTION = """# Accept unambiguous long-option prefixes

You are working in **pallets/click** (starting commit
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, the 8.5.1 release).
Click's parser currently requires every long option to be typed in
full. Add opt-in support for abbreviated long options.

## Requirements

- Add a new `Context` setting `allow_option_abbrev` (a boolean,
  default off). Like `token_normalize_func`, it is inherited from the
  parent context when not set on the child, and it can be set through
  `context_settings` on a command.
- When the setting is on and a typed long option is not an exact
  match, collect every long option of the command that starts with
  the typed text:
  - exactly one match: use that option (both the `--opt value` and
    `--opt=value` forms must work, for value options and flags);
  - more than one match: fail with a usage error (exit code 2) that
    calls the typed option ambiguous and names every candidate;
  - no matches: the existing "no such option" error, unchanged.
- An exact match always wins, even if it is also a prefix of another
  option.
- When the setting is off, parsing behaviour is byte-for-byte what it
  is today.

## Rules

- The existing test suite must keep passing unchanged.
- No new dependencies.
- Hidden tests will exercise the behaviour above through real
  command invocations, including the ambiguous and disabled cases.
"""

_CORE_SIG_OLD = """        token_normalize_func: t.Callable[[str], str] | None = None,
        color: bool | None = None,
        show_default: bool | None = None,
    ) -> None:"""
_CORE_SIG_NEW = """        token_normalize_func: t.Callable[[str], str] | None = None,
        color: bool | None = None,
        show_default: bool | None = None,
        allow_option_abbrev: bool | None = None,
    ) -> None:"""

_CORE_BODY_OLD = """        if token_normalize_func is None and parent is not None:
            token_normalize_func = parent.token_normalize_func
"""
_CORE_BODY_NEW = """        if token_normalize_func is None and parent is not None:
            token_normalize_func = parent.token_normalize_func

        if allow_option_abbrev is None and parent is not None:
            allow_option_abbrev = parent.allow_option_abbrev

        #: Whether the parser accepts a long option typed as an
        #: unambiguous prefix of its full name (for example ``--col``
        #: for ``--color``). Off by default.
        #:
        #: .. versionadded:: 8.6
        self.allow_option_abbrev = bool(allow_option_abbrev)
"""

_PARSER_OLD = """    def _match_long_opt(
        self, opt: str, explicit_value: str | None, state: _ParsingState
    ) -> None:
        if opt not in self._long_opt:
            raise NoSuchOption(opt, possibilities=self._long_opt, ctx=self.ctx)
"""
_PARSER_NEW = """    def _match_long_opt(
        self, opt: str, explicit_value: str | None, state: _ParsingState
    ) -> None:
        if opt not in self._long_opt:
            if self.ctx is not None and self.ctx.allow_option_abbrev and opt:
                matches = sorted(
                    name for name in self._long_opt if name.startswith(opt)
                )

                if len(matches) == 1:
                    opt = matches[0]
                elif len(matches) > 1:
                    raise BadOptionUsage(
                        opt,
                        _(
                            "Option {name!r} is ambiguous, it matches:"
                            " {matches}."
                        ).format(name=opt, matches=", ".join(matches)),
                        ctx=self.ctx,
                    )

        if opt not in self._long_opt:
            raise NoSuchOption(opt, possibilities=self._long_opt, ctx=self.ctx)
"""

EDITS = [
    ("src/click/core.py", _CORE_SIG_OLD, _CORE_SIG_NEW),
    ("src/click/core.py", _CORE_BODY_OLD, _CORE_BODY_NEW),
    ("src/click/parser.py", _PARSER_OLD, _PARSER_NEW),
]

TEST_SRC = '''"""Hidden tests: unambiguous long-option prefixes."""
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
'''

_F = "tests/test_forgebench_option_abbrev.py"
FAIL_TO_PASS = [
    "%s::test_prefix_value_option" % _F,
    "%s::test_prefix_with_equals" % _F,
    "%s::test_prefix_int_option" % _F,
    "%s::test_prefix_flag" % _F,
    "%s::test_ambiguous_prefix_errors_and_names_candidates" % _F,
]
PASS_TO_PASS = [
    "tests/test_parser.py::test_parser_default_prefixes",
    "tests/test_parser.py::test_parser_collects_prefixes",
    "tests/test_options.py::test_prefixes",
    "tests/test_options.py::test_invalid_option",
]

MUTANTS = [
    {
        "name": "single-match-never-resolves",
        "rule": "a unique prefix must resolve to its one matching option",
        "edits": [("src/click/parser.py",
                   "                if len(matches) == 1:",
                   "                if len(matches) == 2:")],
    },
    {
        "name": "ambiguity-silently-ignored",
        "rule": "an ambiguous prefix must error and name the candidates",
        "edits": [("src/click/parser.py",
                   "                elif len(matches) > 1:",
                   "                elif len(matches) > 1000:")],
    },
    {
        "name": "prefix-direction-reversed",
        "rule": "the typed text must be a prefix of the option name, not the reverse",
        "edits": [("src/click/parser.py",
                   "name for name in self._long_opt if name.startswith(opt)",
                   "name for name in self._long_opt if opt.startswith(name)")],
    },
]

DEF = task(
    number=1, slug="option-abbrev",
    title="Accept unambiguous long-option prefixes",
    instruction=INSTRUCTION, edits=EDITS, test_src=TEST_SRC,
    fail_to_pass=FAIL_TO_PASS, pass_to_pass=PASS_TO_PASS,
    mutants=MUTANTS)
