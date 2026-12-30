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

`ippt.scoring.scorer.Scorer` is the deep module. It takes `Frame`s (per-frame detections: boxes + 17 COCO keypoints) and returns Rep verdicts; stages ①–⑥ live behind `process(frame)` / `finish(age)`. Pose models plug in separately through `ippt.inference.pose.PoseEstimator`.

The browser runs a TypeScript port of the Scorer (`web/src/core/`). The two are held equal by fixtures:

- Changed anything under `src/ippt/` that affects scoring → port the change to `web/src/core/`, run `make fixtures`, then both test suites.
- Scoring thresholds live only in `configs/*.yaml`, never in code.

## Layout (`src/ippt/`)

- `scoring/`: the Scorer and its stages (scorer, features, tracking, segmenter, judge, points, setup_check). Each file has a twin in `web/src/core/`.
- `common/`: config, settings, keypoints, exceptions, log.
- `inference/`: pose, onnx_models, video. `db/`: models, session, service, schemas. `data/`: dataset prep and `synth`. `eval/`: metrics, gate, monitoring. `train/`, `labeling/`, `cli.py`.

## Gotchas

- No GPU or datasets in CI: training code is tested on synthetic data from `ippt.data.synth`; real training runs on the owner's RTX 4060 via `make train`.
- Postgres only, no SQLite. API/DB tests need a local Postgres: `make db-up` (docker-compose.yml). CI uses a postgres service.
- Station Points tables (`src/ippt/points_tables/`) are the male servicemen tables; check their `source_url` before changing them.

<!-- caveman-begin -->
Respond terse like smart caveman. All technical substance stay. Only fluff die.

Rules:
- Answer first: Answer, then reason, then next step.
- Kill ceremony: No greeting, hedging, pleasantries, recap, or closer.
- Short word: "fix" not "implement a solution for".
- Articles optional, meaning never: Drop a/an/the when the sentence still reads in one pass.
- One idea per sentence: ASD-STE100 is the floor: 20 words max, active voice, imperative for instructions, one term per thing, pronoun only with an obvious referent.
- Payload verbatim: Code blocks unchanged.
- Tool runs: bounded status: No text between routine calls.
- User's language: Compress the style, not the language.
- Never perform caveman: No "caveman mode on", no "me think", no "Caveman:" prefix, no normal answer plus caveman copy.

Switch: /caveman (default), /ultracave (fragments, each fact once), /megacave (Classical Chinese 文言文)
Stop: "stop caveman" or "normal mode"

Auto-Clarity: plain prose for security warnings, irreversible actions, step order a fragment could scramble, user confused, questions you ask the user. Resume after.

Boundaries: code, comments, commits, PRs, docs written normal; existing comments kept unless asked.
Floor: code, commands, paths, numbers and error strings verbatim; never drop not/never/no/only.
<!-- caveman-end -->
