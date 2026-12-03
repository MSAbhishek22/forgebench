"""Task 2 — "did you mean" suggestions for invalid Choice values
(error-message subsystem of click.types).

Feature: when a value fails Choice validation and one or more
accepted (normalized) choices are close to what was typed, the error
message appends a suggestion: ``Did you mean 'apple'?`` or
``Did you mean one of: 'read', 'real'?``. Distant values get the
message exactly as today.
"""
from .common import task

INSTRUCTION = """# Suggest close matches when a Choice value is invalid

You are working in **pallets/click** (starting commit
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, the 8.5.1 release).
When a user mistypes a `click.Choice` value today, the error lists
the valid choices but gives no hint which one was meant. Add
"did you mean" suggestions to that error.

## Requirements

- Extend `Choice.get_invalid_choice_message` so that, after the
  existing message, it appends a suggestion when the typed value is
  close to one or more of the accepted choices:
  - exactly one close choice: ` Did you mean '<choice>'?`
  - several close choices: ` Did you mean one of: '<a>', '<b>'?`
- Closeness is measured with the standard library's
  `difflib.get_close_matches` (cutoff 0.6, at most 3 suggestions),
  comparing the *normalized* typed value against the *normalized*
  accepted choice strings (the same normalization `convert` uses:
  token normalization and case folding when `case_sensitive=False`).
  Suggestions are shown in their normalized (accepted) form.
- When nothing is close, the message is exactly what it is today —
  no suggestion text is added.
- Valid values are unaffected; only the invalid-value message
  changes.

## Rules

- The existing test suite must keep passing unchanged (it asserts
  the current message for distant values).
- Standard library only; no new dependencies. Note that click
  guards its top-level import weight (tests/test_imports.py): a new
  standard-library import must be lazy — inside the function that
  uses it — not at module top level.
- Hidden tests will check the suggestion text for option and
  argument choices, the multi-suggestion form, and that distant
  values produce no suggestion.
"""

_MSG_OLD = """        choices_str = ", ".join(map(repr, self._normalized_mapping(ctx=ctx).values()))
        return ngettext(
            "{value!r} is not {choice}.",
            "{value!r} is not one of {choices}.",
            len(self.choices),
        ).format(value=value, choice=choices_str, choices=choices_str)
"""
_MSG_NEW = """        choices_str = ", ".join(map(repr, self._normalized_mapping(ctx=ctx).values()))
        message = ngettext(
            "{value!r} is not {choice}.",
            "{value!r} is not one of {choices}.",
            len(self.choices),
        ).format(value=value, choice=choices_str, choices=choices_str)

        # Imported lazily: click keeps its top-level imports light
        # (guarded by tests/test_imports.py).
        from difflib import get_close_matches

        normed_value = self.normalize_choice(choice=value, ctx=ctx)
        suggestions = get_close_matches(
            normed_value,
            list(self._normalized_mapping(ctx=ctx).values()),
            n=3,
            cutoff=0.6,
        )

        if len(suggestions) == 1:
            message += _(" Did you mean {suggestion!r}?").format(
                suggestion=suggestions[0]
            )
        elif suggestions:
            message += _(" Did you mean one of: {suggestions}?").format(
                suggestions=", ".join(map(repr, suggestions))
            )

        return message
"""

EDITS = [
    ("src/click/types.py", _MSG_OLD, _MSG_NEW),
]

TEST_SRC = '''"""Hidden tests: Choice invalid-value suggestions."""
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
'''

_F = "tests/test_forgebench_choice_suggest.py"
FAIL_TO_PASS = [
    "%s::test_suggests_single_close_match" % _F,
    "%s::test_suggests_other_close_match" % _F,
    "%s::test_suggests_for_argument" % _F,
    "%s::test_multiple_suggestions_listed" % _F,
]
PASS_TO_PASS = [
    "tests/test_types/test_Choice.py::test_choice_get_invalid_choice_message",
    "tests/test_options.py::test_invalid_option",
    "tests/test_options.py::test_prefixes",
]

MUTANTS = [
    {
        "name": "cutoff-so-high-nothing-suggests",
        "rule": "close (but not identical) values must produce a suggestion",
        "edits": [("src/click/types.py",
                   "            cutoff=0.6,",
                   "            cutoff=0.99,")],
    },
    {
        "name": "single-suggestion-uses-list-form",
        "rule": "one close choice uses the singular 'Did you mean X?' form",
        "edits": [("src/click/types.py",
                   "        if len(suggestions) == 1:",
                   "        if len(suggestions) == 99:")],
    },
    {
        "name": "suggestions-compared-against-nothing",
        "rule": "suggestions must be drawn from the accepted choices",
        "edits": [("src/click/types.py",
                   "            normed_value,\n            list(self._normalized_mapping(ctx=ctx).values()),",
                   "            normed_value,\n            [],")],
    },
]

DEF = task(
    number=2, slug="choice-suggest",
    title="Suggest close matches for invalid Choice values",
    instruction=INSTRUCTION, edits=EDITS, test_src=TEST_SRC,
    fail_to_pass=FAIL_TO_PASS, pass_to_pass=PASS_TO_PASS,
    mutants=MUTANTS)
