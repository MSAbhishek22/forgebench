# Group a group's commands under help sections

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
