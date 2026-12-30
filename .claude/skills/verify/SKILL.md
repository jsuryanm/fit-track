---
name: verify
description: Run the full local check (Python tests, lint and types, web tests, web build) and report failures.
disable-model-invocation: true
---

Run in order, stop at the first failure and show the shortest decisive error line:

1. `make lint`
2. `uv run --all-extras pytest -q`
3. `make web-test`
4. `make web-build`

Report pass or fail per step. Do not claim success for a step you did not run.
