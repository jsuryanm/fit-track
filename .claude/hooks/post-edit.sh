#!/usr/bin/env bash
# PostToolUse (Edit|Write): format and autofix Python. Parity reminders live in .claude/rules/scoring-parity.md.
set -uo pipefail
path=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["tool_input"].get("file_path",""))')
rel=${path#"$CLAUDE_PROJECT_DIR"/}

case "$rel" in
  *.py)
    cd "$CLAUDE_PROJECT_DIR" && uv run --quiet ruff format "$path" >/dev/null 2>&1
    uv run --quiet ruff check --fix "$path" 2>&1 | head -20 >&2 || true ;;
esac
exit 0
