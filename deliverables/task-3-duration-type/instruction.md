# Add a Duration parameter type

You are working in **pallets/click** (starting commit
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, the 8.5.1 release).
Click has parameter types for dates, numbers, paths and files, but
nothing for durations. Add one.

## Requirements

- Add a parameter type class `Duration` in `click.types`, exported
  from the top-level `click` package both as the class (`Duration`)
  and as a singleton instance (`DURATION`), following the pattern of
  the existing types. Its type name is `duration`.
- `convert` accepts:
  - a `datetime.timedelta` — returned unchanged;
  - an `int`/`float` — that many seconds;
  - a string of one or more `<number><unit>` components, optionally
    separated by whitespace, where the number may be fractional and
    the unit is one of `w` (weeks), `d` (days), `h` (hours),
    `m` (minutes), `s` (seconds), `ms` (milliseconds). A component
    without a unit is a number of seconds. Examples: `"90s"`,
    `"1h30m"`, `"2d"`, `"1w"`, `"500ms"`, `"45"`, `"1.5h"`.
  - The result is always a `datetime.timedelta` equal to the sum of
    the components.
- Anything else (unknown unit, trailing garbage, empty string) is
  rejected through the normal parameter failure path with the
  message `'<value>' is not a valid duration.` (exit code 2 when it
  comes from the command line).

## Rules

- The existing test suite must keep passing unchanged.
- Standard library only; no new dependencies.
- Hidden tests will convert values through real command invocations
  and by calling the type directly.
