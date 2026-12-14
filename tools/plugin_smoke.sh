#!/usr/bin/env bash
# Native Claude Code plugin smoke test (WP4.7, QP-PAR-U01, U02, U43).
# Runs in a throwaway CLAUDE_CONFIG_DIR and HOME, so it never touches a real user's
# configuration. Uses only local plugin commands: validate, marketplace add (from this
# checkout), install, list and details. No model calls and no credentials.
# Usage: tools/plugin_smoke.sh [claude-binary]
# Prepared with AI assistance.
set -euo pipefail
CLAUDE_BIN="${1:-claude}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
export CLAUDE_CONFIG_DIR="$WORK/config" HOME="$WORK/home"
mkdir -p "$CLAUDE_CONFIG_DIR" "$HOME"
run() { echo "+ claude $*"; "$CLAUDE_BIN" "$@" 2>&1 | tee "$WORK/out"; }
expect() { grep -q -- "$1" "$WORK/out" || { echo "smoke: expected '$1'" >&2; exit 1; }; }
echo "Claude Code: $("$CLAUDE_BIN" --version 2>&1 | head -1)"
run plugin validate "$REPO";                                   expect "Validation passed"
run plugin marketplace add "$REPO";                            expect "quantum-preflight"
run plugin install quantum-preflight@quantum-preflight;        expect "Successfully installed"
run plugin list;                                               expect "quantum-preflight@quantum-preflight"
expect "enabled"
run plugin details quantum-preflight;                          expect "Skills (1)  quantum-preflight"
echo "smoke: ok"
