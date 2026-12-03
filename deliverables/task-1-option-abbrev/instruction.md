# Accept unambiguous long-option prefixes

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
