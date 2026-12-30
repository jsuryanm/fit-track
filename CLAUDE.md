# CLAUDE.md

@AGENTS.md

## Claude Code specifics

- Skills: `verify` (full check run).
- Hooks in `.claude/hooks/` block edits to protected files and run checks after edits. Don't bypass them.

## Workflow

- Read `GLOSSARY.md` before naming anything. Use its terms exactly.
- Done means `make test lint` pass. Report failures with output; don't claim success otherwise.
- Current focus is fine-tuning; deployment code is on the `deployment` branch.

## Don't

- No hardcoded scoring thresholds. They live in `configs/*.yaml`.
- No `aws s3 rm|sync` or `git push --force` without explicit user ask.
- Don't read `.env*` files.
- Don't run `make train` / `make data` in CI or sandbox: needs GPU and datasets.

## Known issues

- Windows `*:Zone.Identifier` files may appear (WSL). Don't commit them.
