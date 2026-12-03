"""Four-gate validation for click task packages.

Same discipline as the CartSathi gauntlet (validate.py), re-targeted
at pallets/click: every gate is a real pytest subprocess run in a
fresh clone of the base repo at the pinned commit.

  G1  base + solution patch + hidden tests:
      every fail_to_pass AND pass_to_pass test passes   (solvable)
  G2  base + hidden tests only:
      every fail_to_pass test FAILS and every pass_to_pass test
      passes                                            (task is real,
                                                         lists are honest)
  G3  base + patch + one mutant break + hidden tests:
      at least one fail_to_pass test fails per mutant   (tests detect
                                                         wrong behaviour)
  G4  base + solution patch, NO hidden tests:
      the full upstream click suite passes              (no regression)
"""
import os
import re
import subprocess
from pathlib import Path

from . import clickbase

TIMEOUT_S = 900

_COUNT_RES = {
    "passed": re.compile(r"(\d+) passed"),
    "failed": re.compile(r"(\d+) failed"),
    "errors": re.compile(r"(\d+) errors?"),
    "skipped": re.compile(r"(\d+) skipped"),
}


def _parse_counts(output):
    counts = {}
    for key, rx in _COUNT_RES.items():
        found = rx.findall(output)
        counts[key] = int(found[-1]) if found else 0
    return counts


def _run_pytest(tree, ids):
    env = dict(os.environ)
    env["PYTHONPATH"] = str(Path(tree) / "src")
    args = [clickbase.python_bin(), "-m", "pytest", "-q",
            "-p", "no:cacheprovider"]
    args += list(ids) if ids else ["tests"]
    proc = subprocess.run(
        args, cwd=str(tree), env=env, capture_output=True, text=True,
        timeout=TIMEOUT_S)
    output = proc.stdout + proc.stderr
    return {"returncode": proc.returncode, "output": output,
            **_parse_counts(output)}


def _write_tests(tree, task_def):
    path = Path(tree) / "tests" / task_def["test_file"]
    path.write_text(task_def["test_src"])


def _summary(run):
    return {"pass": False, "ran": run["passed"] + run["failed"]
            + run["errors"] + run["skipped"],
            "passed": run["passed"], "failed": run["failed"],
            "errors": run["errors"], "skipped": run["skipped"],
            "returncode": run["returncode"]}


def validate_click_package(task_def, patch_text):
    """Run all four gates. Returns a JSON-serialisable evidence dict
    whose 'logs' hold the full pytest output of every run."""
    ftp = task_def["fail_to_pass"]
    ptp = task_def["pass_to_pass"]
    both = ftp + ptp
    evidence = {"gates": {}, "mutants": [], "logs": {}}

    # G1: patched tree must pass everything.
    tree = clickbase.fresh_tree()
    try:
        clickbase.apply_patch(tree, patch_text)
        _write_tests(tree, task_def)
        run = _run_pytest(tree, both)
    finally:
        clickbase.drop_tree(tree)
    g1 = _summary(run)
    g1["pass"] = bool(run["returncode"] == 0
                      and run["passed"] == len(both)
                      and run["failed"] == 0 and run["errors"] == 0)
    evidence["gates"]["G1_reference_passes_feature_tests"] = g1
    evidence["logs"]["g1_reference.log"] = run["output"]

    # G2: untouched base must fail fail_to_pass, pass pass_to_pass.
    tree = clickbase.fresh_tree()
    try:
        _write_tests(tree, task_def)
        run = _run_pytest(tree, both)
    finally:
        clickbase.drop_tree(tree)
    g2 = _summary(run)
    g2["pass"] = bool(run["failed"] + run["errors"] == len(ftp)
                      and run["passed"] == len(ptp))
    evidence["gates"]["G2_untouched_repo_fails_feature_tests"] = g2
    evidence["logs"]["g2_base.log"] = run["output"]

    # G3: every mutant must be killed by the feature tests.
    killed = 0
    for mutant in task_def["mutants"]:
        tree = clickbase.fresh_tree()
        try:
            clickbase.apply_patch(tree, patch_text)
            clickbase.apply_edits(tree, mutant["edits"])
            _write_tests(tree, task_def)
            run = _run_pytest(tree, ftp)
        finally:
            clickbase.drop_tree(tree)
        dead = bool(run["failed"] + run["errors"] >= 1)
        killed += 1 if dead else 0
        evidence["mutants"].append({
            "name": mutant["name"], "rule": mutant["rule"],
            "killed": dead, "failed": run["failed"],
            "errors": run["errors"], "passed": run["passed"]})
        evidence["logs"]["g3_mutant_%s.log" % mutant["name"]] = run["output"]
    total = len(task_def["mutants"])
    evidence["gates"]["G3_mutants_killed"] = {
        "pass": bool(total > 0 and killed == total),
        "killed": killed, "total": total,
        "kill_rate": (killed / total) if total else 0.0}

    # G4: the full upstream suite on the patched tree.
    tree = clickbase.fresh_tree()
    try:
        clickbase.apply_patch(tree, patch_text)
        run = _run_pytest(tree, None)
    finally:
        clickbase.drop_tree(tree)
    g4 = _summary(run)
    g4["pass"] = bool(run["returncode"] == 0 and run["failed"] == 0
                      and run["errors"] == 0)
    evidence["gates"]["G4_existing_suite_still_passes"] = g4
    evidence["logs"]["g4_full_suite.log"] = run["output"]

    evidence["all_gates_pass"] = all(
        g["pass"] for g in evidence["gates"].values())
    return evidence
