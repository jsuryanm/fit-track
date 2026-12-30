---
name: port-scorer-change
description: Port a Python Scorer change to the TypeScript core and regenerate parity fixtures. Use after editing src/ippt/scoring or src/ippt/common.
disable-model-invocation: true
---

1. `git diff -- src/ippt/scoring src/ippt/common configs` to see what changed.
2. Apply the equivalent change to the matching file in `web/src/core/`. Keep thresholds in config, not code.
3. `make fixtures`
4. `make test lint web-test`
5. Run the `parity-reviewer` subagent on the final diff and fix what it reports.
6. Report which files were ported and the test results.
