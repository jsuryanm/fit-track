# CLAUDE.md

@AGENTS.md

## Claude Code specifics

- Path-scoped rules live in `.claude/rules/` (scorer parity, API/DB). They load when you touch matching files.
- After any change under `src/ippt/scoring/`, `src/ippt/common/`, `web/src/core/` or `configs/`, run the `parity-reviewer` subagent, then `make test lint web-test`.
- Skills: `port-scorer-change` (Python to TS port), `verify` (full check run).
- Hooks in `.claude/hooks/` block edits to protected files and run checks after edits. Don't bypass them.

## Workflow

- Read `GLOSSARY.md` before naming anything. Use its terms exactly.
- Done means `make test lint web-test` pass. Report failures with output; don't claim success otherwise.
- Never hand-edit `web/src/core/data/` or `__fixtures__/`. Run `make fixtures`.
- Schema change means new Alembic revision in `migrations/versions/`. Never edit `0001_initial.py`.
- After API model changes run `make openapi`.

## Don't

- No hardcoded scoring thresholds. They live in `configs/*.yaml`.
- No `aws s3 rm|sync` or `git push --force` without explicit user ask.
- AWS deployment (infra, deploy workflows, re-score Lambda) is on the `deployment` branch, not here.
- Don't read `.env*` files.
- Don't run `make train` / `make data` in CI or sandbox: needs GPU and datasets.

## Known issues

- `mypy src` reports type errors (string vs `Literal`, missing annotations); CI doesn't run mypy.
- Windows `*:Zone.Identifier` files may appear (WSL). Don't commit them.
