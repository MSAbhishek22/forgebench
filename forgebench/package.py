"""PACKAGE stage: assemble a Harbor-format task package.

Layout (terminal-bench / Harbor style — task definition, instruction,
environment, tests, solution). The exact schema Innodata pins, if any,
is still an open verification item (see STATUS.md); every package also
carries spec.json and VALIDATION.md so the evidence stands on its own.
"""
import hashlib
import shutil
from pathlib import Path

from .spec import spec_to_json
from .validate import SAMPLE_REPO

_DOCKERFILE = """FROM python:3.12-slim
WORKDIR /app
COPY repo/ /app/
CMD ["/bin/bash"]
"""

_RUN_TESTS = """#!/bin/bash
# Runs the hidden feature tests and the regression suite against the
# candidate repository at /app.
set -e
cp tests/test_feature.py /app/tests/test_feature.py
cp tests/test_regression.py /app/tests/test_regression.py
cd /app
python -m unittest tests.test_feature tests.test_regression
"""

_SOLVE = """#!/bin/bash
# Applies the reference implementation to the repository at /app.
set -e
cp solution/files/cartsathi/{module}.py /app/cartsathi/{module}.py
"""


def _write(root, rel, text):
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def instruction_text(spec):
    reqs = "\n".join("- %s" % r for r in spec["requirements"])
    return """# {title}

You are working in **{repo}**, a small Python shopping-cart library
(starting commit `{commit}`). The library has no feature described
below yet. Implement it exactly as specified.

## Requirements

{reqs}

## Rules

- Add the new module named above; do not change the public behaviour
  of the existing code. The repo's existing test suite
  (`tests/test_cart.py`) must keep passing unchanged.
- Money is always integer cents. Do not use floats for money.
- Standard library only; no new dependencies.
- Hidden tests will verify the feature behaviour described above,
  including the boundary cases (exactly at a threshold, exactly at a
  cap, exactly at an expiry).
""".format(title=spec["title"], repo=spec["starting_repo"],
           commit=spec["starting_commit"], reqs=reqs)


def task_yaml(spec):
    return """id: {task_id}
title: {title}
family: {family}
seed: {seed}
starting_repo: {repo}
starting_commit: {commit}
feature_module: cartsathi/{module}.py
generator: ForgeBench
""".format(task_id=spec["task_id"], title=spec["title"],
           family=spec["family"], seed=spec["seed"],
           repo=spec["starting_repo"], commit=spec["starting_commit"],
           module=spec["module"])


def validation_md(spec, evidence):
    g = evidence["gates"]
    g1 = g["G1_reference_passes_feature_tests"]
    g2 = g["G2_untouched_repo_fails_feature_tests"]
    g3 = g["G3_mutants_killed"]
    g4 = g["G4_existing_suite_still_passes"]

    def mark(ok):
        return "PASS" if ok else "FAIL"

    lines = [
        "# Validation evidence — %s" % spec["task_id"],
        "",
        "Generated and validated by ForgeBench. Every number below comes "
        "from a real subprocess test run at generation time (Python "
        "unittest, fresh copy of the starting repo per run).",
        "",
        "- Family: %s" % spec["family"],
        "- Seed: %d" % spec["seed"],
        "- Starting repo: %s @ %s" % (spec["starting_repo"],
                                     spec["starting_commit"]),
        "- Feature module: `cartsathi/%s.py`" % spec["module"],
        "",
        "## Four gates",
        "",
        "| Gate | Result | Detail |",
        "|---|---|---|",
        "| G1 reference passes feature tests | %s | %d tests ran, "
        "%d failures, %d errors |"
        % (mark(g1["pass"]), g1["ran"], g1["failures"], g1["errors"]),
        "| G2 untouched repo fails feature tests | %s | %d tests ran, "
        "%d failures, %d errors |"
        % (mark(g2["pass"]), g2["ran"], g2["failures"], g2["errors"]),
        "| G3 mutants killed | %s | %d of %d killed |"
        % (mark(g3["pass"]), g3["killed"], g3["total"]),
        "| G4 existing suite still passes on reference | %s | %d tests "
        "ran, %d failures, %d errors |"
        % (mark(g4["pass"]), g4["ran"], g4["failures"], g4["errors"]),
        "",
        "## Mutants (spec-derived breaks of the reference)",
        "",
        "| Mutant | Rule it breaks | Killed |",
        "|---|---|---|",
    ]
    for m in evidence["mutants"]:
        lines.append("| %s | %s | %s |"
                     % (m["name"], m["rule"], mark(m["killed"])))
    lines += [
        "",
        "**All gates pass: %s**" % mark(evidence["all_gates_pass"]),
        "",
    ]
    return "\n".join(lines)


def write_package(spec, impl_src, tests_src, evidence, out_root):
    pkg = Path(out_root) / spec["task_id"]
    if pkg.exists():
        shutil.rmtree(pkg)
    pkg.mkdir(parents=True)
    _write(pkg, "task.yaml", task_yaml(spec))
    _write(pkg, "instruction.md", instruction_text(spec))
    _write(pkg, "spec.json", spec_to_json(spec))
    _write(pkg, "VALIDATION.md", validation_md(spec, evidence))
    _write(pkg, "environment/Dockerfile", _DOCKERFILE)
    shutil.copytree(
        SAMPLE_REPO, pkg / "environment" / "repo", dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
    _write(pkg, "tests/test_feature.py", tests_src)
    regression = (SAMPLE_REPO / "tests" / "test_cart.py").read_text()
    _write(pkg, "tests/test_regression.py", regression)
    _write(pkg, "tests/run_tests.sh", _RUN_TESTS)
    _write(pkg, "solution/solve.sh", _SOLVE.format(module=spec["module"]))
    _write(pkg, "solution/files/cartsathi/%s.py" % spec["module"], impl_src)
    return pkg


def tree_hash(root):
    """Deterministic hash of every file in a package tree."""
    root = Path(root)
    h = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_file():
            h.update(str(path.relative_to(root)).encode())
            h.update(b"\0")
            h.update(path.read_bytes())
            h.update(b"\0")
    return h.hexdigest()
