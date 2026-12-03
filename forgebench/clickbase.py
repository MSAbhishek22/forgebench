"""Base-repository handling for the Innodata deliverable target.

The official spec (see ../PORTAL_READ_29NOV.md) fixes the base repo to
one of three; ForgeBench uses **pallets/click** (Python, pytest),
pinned at the 8.5.1 release commit, where the full upstream suite
passes (2434 passed, 24 skipped, 1 xfailed — measured 29 Nov 2026).

A local clone of the repo lives next to this project at
``../click-base`` (override with the FORGEBENCH_CLICK_CLONE env var).
Every validation run works on a fresh clone of that repository checked
out at the pinned commit, so evidence is a real run against the real
base — never an in-process approximation.
"""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
_INFO = json.loads(
    (Path(__file__).resolve().parent / "click_repo.json").read_text())

REPO_NAME = _INFO["repo"]            # "pallets/click"
BASE_COMMIT = _INFO["commit"]        # full 40-char hash
BASE_TAG = _INFO.get("tag", "")


def clone_path():
    env = os.environ.get("FORGEBENCH_CLICK_CLONE")
    if env:
        return Path(env)
    return BASE_DIR.parent / "click-base"


def python_bin():
    """Interpreter used for validation runs: the project venv (which
    has pytest), falling back to the current interpreter."""
    venv = BASE_DIR.parent / ".venv" / "bin" / "python"
    if venv.exists():
        return str(venv)
    import sys
    return sys.executable


def fresh_tree():
    """A fresh local clone of the base repo at the pinned commit."""
    src = clone_path()
    if not src.exists():
        raise RuntimeError(
            "click clone not found at %s — clone "
            "https://github.com/pallets/click there first" % src)
    dst = Path(tempfile.mkdtemp(prefix="forgebench-click-"))
    subprocess.run(
        ["git", "clone", "--quiet", str(src), str(dst)],
        check=True, capture_output=True, text=True, timeout=300)
    subprocess.run(
        ["git", "-C", str(dst), "checkout", "--quiet", BASE_COMMIT],
        check=True, capture_output=True, text=True, timeout=120)
    return dst


def drop_tree(path):
    shutil.rmtree(path, ignore_errors=True)


def apply_edits(tree, edits):
    """Apply (relpath, old, new) snippet replacements to a tree.

    Every ``old`` snippet must occur exactly once in its file — a spec
    that does not apply cleanly is a factory bug, not a partial edit.
    """
    for relpath, old, new in edits:
        path = Path(tree) / relpath
        text = path.read_text()
        count = text.count(old)
        if count != 1:
            raise ValueError(
                "edit anchor occurs %d times (expected 1) in %s"
                % (count, relpath))
        path.write_text(text.replace(old, new))


def make_patch(tree):
    """The working tree's changes as a unified diff (solution.patch)."""
    subprocess.run(["git", "-C", str(tree), "add", "-A"],
                   check=True, capture_output=True, text=True, timeout=120)
    proc = subprocess.run(
        ["git", "-C", str(tree), "diff", "--cached"],
        check=True, capture_output=True, text=True, timeout=120)
    return proc.stdout


def apply_patch(tree, patch_text):
    patch_file = Path(tree) / ".forgebench-solution.patch"
    patch_file.write_text(patch_text)
    try:
        subprocess.run(
            ["git", "-C", str(tree), "apply", str(patch_file)],
            check=True, capture_output=True, text=True, timeout=120)
    finally:
        patch_file.unlink(missing_ok=True)
