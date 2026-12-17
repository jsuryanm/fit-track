#!/usr/bin/env bash
# PreToolUse (Edit|Write): block edits to generated or lock files. Exit 2 = block, message goes to Claude.
set -euo pipefail
path=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["tool_input"].get("file_path",""))')
rel=${path#"$CLAUDE_PROJECT_DIR"/}

block() { echo "Blocked: $rel is $1. $2" >&2; exit 2; }

case "$rel" in
  .env|.env.*)                          block "a secrets file" "Ask the user." ;;
  uv.lock|web/package-lock.json)        block "a lock file" "Use uv or npm to change dependencies." ;;
  tests/fixtures/*|web/src/core/__fixtures__/*|web/src/worker/__fixtures__/*|web/src/core/data/*)
                                        block "generated" "Edit the Python source, then run 'make fixtures'." ;;
  web/src/api/schema.d.ts|web/src/api/openapi.json)
                                        block "generated" "Change services/api or common/schemas.py, then run 'make openapi'." ;;
  migrations/versions/*)
    [[ -e "$path" ]] && block "an applied migration" "Add a new revision instead of editing history." ;;
  data/raw/*)                           block "raw dataset input" "Raw data is read-only (see data/LICENSES.md)." ;;
esac
exit 0
