"""One-command pipeline for a click task: SPECIFY -> IMPLEMENT ->
TESTGEN -> VALIDATE -> PACKAGE, re-targeted at the official Innodata
spec (pallets/click base, Harbor task.toml layout).

  python -m forgebench.cli click --task 1
  python -m forgebench.cli click --all
"""
from . import clickbase
from .click_package import write_click_package
from .click_validate import validate_click_package
from .clicktasks import get_task
from .package import tree_hash


def build_click_package(task_key, out_root):
    task_def = get_task(task_key)

    # IMPLEMENT: apply the spec's edits to a fresh base tree and let
    # git produce the solution patch.
    tree = clickbase.fresh_tree()
    try:
        clickbase.apply_edits(tree, task_def["edits"])
        patch_text = clickbase.make_patch(tree)
    finally:
        clickbase.drop_tree(tree)
    if not patch_text.strip():
        raise RuntimeError("solution patch is empty for %s"
                           % task_def["task_id"])

    # VALIDATE: the four gates (TESTGEN's hidden tests are inputs).
    evidence = validate_click_package(task_def, patch_text)

    # PACKAGE: official layout + evidence.
    pkg = write_click_package(task_def, patch_text, evidence, out_root)
    return {
        "task_id": task_def["task_id"],
        "title": task_def["title"],
        "all_gates_pass": evidence["all_gates_pass"],
        "gates": {k: v["pass"] for k, v in evidence["gates"].items()},
        "mutants_killed": evidence["gates"]["G3_mutants_killed"]["killed"],
        "mutants_total": evidence["gates"]["G3_mutants_killed"]["total"],
        "package_dir": str(pkg),
        "tree_hash": tree_hash(pkg),
    }
