# Suggest close matches when a Choice value is invalid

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
