# Let group commands have aliases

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
