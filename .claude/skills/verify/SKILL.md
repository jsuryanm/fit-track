---
name: verify
description: Run the full local check (lint, types, Python tests) and report failures.
disable-model-invocation: true
---

Run in order, stop at the first failure and show the shortest decisive error line:

1. `make lint`
2. `uv run --all-extras pytest -q`

Report pass or fail per step. Do not claim success for a step you did not run.
