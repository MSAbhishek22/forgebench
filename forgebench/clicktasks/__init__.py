"""The five deliverable task definitions for pallets/click.

Each task is a plain dict (see common.task) produced by one module in
this package. A definition carries everything the pipeline stages
need:

  SPECIFY    number, slug, title, instruction (frozen into the package)
  IMPLEMENT  edits — (relpath, old, new) snippet replacements against
             the pinned base commit; the solution patch is generated
             from them with git, never hand-written as a diff
  TESTGEN    test_file + test_src — the hidden pytest file
  VALIDATE   fail_to_pass / pass_to_pass node-id lists, mutants —
             (name, rule, edits) breaks of the reference implementation

All five tasks are feature development (new behaviour), per the
official spec; none is a bug fix, and no two share a subsystem:
parser, error messages, parameter types, command resolution, and
help formatting.
"""
from . import (task1_abbrev, task2_choice_suggest, task3_duration,
               task4_aliases, task5_sections)

_MODULES = [task1_abbrev, task2_choice_suggest, task3_duration,
            task4_aliases, task5_sections]

TASKS = {}
for _mod in _MODULES:
    TASKS[_mod.DEF["task_id"]] = _mod.DEF
    TASKS[str(_mod.DEF["number"])] = _mod.DEF
    TASKS[_mod.DEF["slug"]] = _mod.DEF

ALL_TASK_IDS = [m.DEF["task_id"] for m in _MODULES]


def get_task(key):
    return TASKS[str(key)]
