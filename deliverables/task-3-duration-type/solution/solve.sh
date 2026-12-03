#!/bin/bash
# Applies the reference solution patch to the repository.
set -e
REPO="${CLICK_REPO:-/app}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
git -C "$REPO" apply "$SCRIPT_DIR/solution.patch"
