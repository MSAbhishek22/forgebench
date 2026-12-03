#!/bin/bash
# Verifier entry point for task-4-command-aliases: copies the hidden tests into
# the repository and runs the fail_to_pass + pass_to_pass sets.
set -e
REPO="${CLICK_REPO:-/app}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PKG_DIR="$(dirname "$SCRIPT_DIR")"
cp "$SCRIPT_DIR/test_forgebench_command_aliases.py" "$REPO/tests/"
cd "$REPO"
IDS="$(python3 -c "import json, sys; print(' '.join(json.load(open(sys.argv[1])) + json.load(open(sys.argv[2]))))" "$PKG_DIR/fail_to_pass.json" "$PKG_DIR/pass_to_pass.json")"
PYTHONPATH="$REPO/src" python3 -m pytest $IDS -q
