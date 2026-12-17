# AGENTS.md

Scores IPPT push-up and sit-up Attempts from a phone camera the way the SAF's ELISS station does.

## Read first

- **Vocabulary**: `GLOSSARY.md`. Use its terms exactly (Attempt, Rep, Valid Rep, No-count, Subject, …) in code, tests and docs.
- **What to build and why**: `SPEC.md`. Decisions that are hard to reverse: `docs/adr/`.

## Commands

- Python tests: `uv run pytest` · lint/types: `make lint`
- Web tests: `cd web && npm test`
- Everything else: `make help`-style targets in `Makefile`.

## The seam that matters

`ippt.scoring.Scorer` is the deep module. It takes `Frame`s (per-frame detections: boxes + 17 COCO keypoints) and returns Rep verdicts; stages ①–⑥ live behind `process(frame)` / `finish(age)`. Pose models plug in separately through `ippt.pose.PoseEstimator`.

The browser runs a TypeScript port of the Scorer (`web/src/core/`). The two are held equal by fixtures:

- Changed anything under `src/ippt/` that affects scoring → port the change to `web/src/core/`, run `make fixtures`, then both test suites.
- Scoring thresholds live only in `configs/*.yaml`, never in code.

## Gotchas

- No GPU or datasets in CI: training code is tested on synthetic data from `ippt.synth`; real training runs on the owner's RTX 4060 via `make train`.
- API tests run on SQLite; JSON columns use `JSON().with_variant(JSONB, "postgresql")` so the same models run on Neon Postgres.
- Station Points tables (`src/ippt/points_tables/`) are the male servicemen tables; check their `source_url` before changing them.
