"""The four-gate validation gauntlet.

Every gate runs the generated tests in a fresh temporary copy of the
sample repo, in a subprocess, so a package's evidence is a real run —
never the factory grading its own homework in-process.

  G1  reference implementation passes the feature tests   (solvable)
  G2  untouched repo FAILS the feature tests              (task is real)
  G3  each spec-derived mutant FAILS the feature tests    (tests detect
                                                           wrong behaviour)
  G4  the repo's own suite still passes on the reference  (no regression)
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .mutants import apply_mutant

BASE_DIR = Path(__file__).resolve().parent.parent
SAMPLE_REPO = BASE_DIR / "sample_repo"
TIMEOUT_S = 120

_RAN_RE = re.compile(r"Ran (\d+) test")
_FAIL_RE = re.compile(r"failures=(\d+)")
_ERR_RE = re.compile(r"errors=(\d+)")


def _copy_base(dst):
    shutil.copytree(
        SAMPLE_REPO, dst, dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))


def _write(root, rel, text):
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def _run_modules(workdir, modules):
    env = dict(os.environ)
    env["PYTHONPATH"] = str(workdir)
    proc = subprocess.run(
        [sys.executable, "-m", "unittest"] + modules,
        cwd=str(workdir), env=env, capture_output=True, text=True,
        timeout=TIMEOUT_S)
    out = proc.stdout + proc.stderr
    ran_m = _RAN_RE.search(out)
    fail_m = _FAIL_RE.search(out)
    err_m = _ERR_RE.search(out)
    return {
        "ran": int(ran_m.group(1)) if ran_m else 0,
        "failures": int(fail_m.group(1)) if fail_m else 0,
        "errors": int(err_m.group(1)) if err_m else 0,
        "ok": proc.returncode == 0,
        "returncode": proc.returncode,
    }


def _tree(module, impl_src, tests_src, with_impl=True):
    root = Path(tempfile.mkdtemp(prefix="forgebench-gate-"))
    _copy_base(root)
    if with_impl and impl_src is not None:
        _write(root, "cartsathi/%s.py" % module, impl_src)
    if tests_src is not None:
        _write(root, "tests/test_feature.py", tests_src)
    return root


def validate_package(spec, impl_src, tests_src, mutant_list):
    """Run all four gates. Returns a JSON-serialisable evidence dict."""
    module = spec["module"]
    evidence = {"gates": {}, "mutants": []}

    # G1 + G4 share the reference tree.
    ref = _tree(module, impl_src, tests_src)
    try:
        g1 = _run_modules(ref, ["tests.test_feature"])
        g4 = _run_modules(ref, ["tests.test_cart"])
    finally:
        shutil.rmtree(ref, ignore_errors=True)
    evidence["gates"]["G1_reference_passes_feature_tests"] = {
        "pass": bool(g1["ok"] and g1["ran"] > 0), **g1}
    evidence["gates"]["G4_existing_suite_still_passes"] = {
        "pass": bool(g4["ok"] and g4["ran"] > 0), **g4}

    # G2: the untouched repo must fail the feature tests.
    base = _tree(module, None, tests_src, with_impl=False)
    try:
        g2 = _run_modules(base, ["tests.test_feature"])
    finally:
        shutil.rmtree(base, ignore_errors=True)
    evidence["gates"]["G2_untouched_repo_fails_feature_tests"] = {
        "pass": bool(not g2["ok"] and (g2["failures"] + g2["errors"]) > 0), **g2}

    # G3: every mutant must be killed by the feature tests.
    killed = 0
    for mutant in mutant_list:
        mutant_src = apply_mutant(impl_src, mutant)
        mtree = _tree(module, mutant_src, tests_src)
        try:
            run = _run_modules(mtree, ["tests.test_feature"])
        finally:
            shutil.rmtree(mtree, ignore_errors=True)
        dead = bool(not run["ok"] and (run["failures"] + run["errors"]) > 0)
        killed += 1 if dead else 0
        evidence["mutants"].append({
            "name": mutant["name"], "rule": mutant["rule"],
            "killed": dead, "ran": run["ran"],
            "failures": run["failures"], "errors": run["errors"]})
    total = len(mutant_list)
    evidence["gates"]["G3_mutants_killed"] = {
        "pass": bool(total > 0 and killed == total),
        "killed": killed, "total": total,
        "kill_rate": (killed / total) if total else 0.0}

    evidence["all_gates_pass"] = all(
        g["pass"] for g in evidence["gates"].values())
    return evidence
