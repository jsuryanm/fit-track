# Code guide

How this codebase works, in plain words. Read it top to bottom once, then use the section headings as a map.

Words with a capital letter (**Attempt**, **Rep**, **Valid Rep**, **No-count**, **Subject**, **Station**, …) are
defined in [`GLOSSARY.md`](../GLOSSARY.md). The reasoning behind big choices is in [`SPEC.md`](../SPEC.md) and
[`docs/adr/`](./adr/).

---

## 1. The big picture

The product scores push-up and sit-up **Attempts** from a phone camera, the way the SAF's ELISS station does.

```
 phone camera
     │  video frames
     ▼
 ② Pose model (YOLO26-pose, ONNX)         finds people + 17 body keypoints in each frame
     │  Frame = boxes + keypoints
     ▼
 ┌────────────── Scorer ──────────────┐
 │ ③ Subject Lock    who is scored?   │
 │ features          angles, ratios   │
 │ ④ Rep Segmenter   where is each Rep│
 │ ⑤ Rep Judge       Valid or No-count│   ← "the Scorer": src/ippt/scoring/scorer.py
 │ ⑥ Station Points  what is it worth │
 └────────────────────────────────────┘
     │  AttemptResult
     ▼
 browser shows result ──► API (FastAPI on Lambda) ──► Postgres
     │ opt-in clip
     └──► S3 ──► re-score Lambda ──► same Scorer, run on the server ──► Postgres
```

Three things to remember:

1. **One scoring brain, two languages.** The Scorer exists in Python (`src/ippt/scoring/`) and in TypeScript
   (`web/src/core/`). The browser uses the TypeScript one live; the server uses the Python one for re-scoring.
   Shared test files (**fixtures**) force them to agree.
2. **The Scorer never sees pixels.** It receives **Frames** of keypoints. That makes it small, fast and testable
   with fake data.
3. **Thresholds live in YAML**, never in code (`configs/*.yaml`).

---

## 2. Folder map

| Path | What lives there |
|------|------------------|
| `src/ippt/scoring/` | The Scorer and its stages |
| `src/ippt/common/` | Config loading, settings, keypoint types, errors, logging |
| `src/ippt/inference/` | Running ONNX models on frames and videos |
| `src/ippt/db/` | Database models, sessions, the one "save an Attempt" function |
| `src/ippt/data/` | Dataset preparation and the synthetic data generator |
| `src/ippt/train/` | Training code (pose, Rep Segmenter, learned judge) and ONNX export |
| `src/ippt/eval/` | Metrics, the eval gate, drift monitoring |
| `src/ippt/labeling/` | Label Studio helpers, teacher labelling, rater agreement |
| `src/ippt/points_tables/` | IPPT points tables (JSON) |
| `src/ippt/cli.py` | `python -m ippt.cli …` commands used by `make` and DVC |
| `services/api/` | The FastAPI app (runs on Lambda) |
| `services/rescore/` | The re-score Lambda (runs when a clip lands in S3) |
| `web/` | React + Vite app; `web/src/core/` is the TypeScript Scorer |
| `configs/` | All thresholds and training settings |
| `migrations/` | Alembic database migrations |
| `infra/` | AWS SAM template (`template.yaml`) |
| `tests/` | Python tests (mirrors `src/ippt/`) |
| `scripts/` | Helper scripts (fixtures, OpenAPI export, retrain) |
| `notebooks/` | Teaching notebooks for the frameworks used. Not part of the product |

The `__init__.py` files in `scoring/`, `common/` and `inference/` are empty on purpose. Import from the module that
defines a name, for example `from ippt.scoring.scorer import Scorer`.

---

## 3. The scoring pipeline

### 3.1 Frames and keypoints (`common/keypoints.py`)

A **`Frame`** is one video frame after pose: a time in milliseconds (`t_ms`) and a list of **`Detection`s**.
A `Detection` is one person: a box plus 17 keypoints (COCO order: nose, eyes, ears, shoulders, elbows, wrists, hips,
knees, ankles). Each keypoint has `x`, `y` and a confidence. `KP` names the 17 indices.

### 3.2 The Scorer (`scoring/scorer.py`)

```python
scorer = Scorer(station, phase_model, rulebook, cfg, learned_judge=None)
for frame in frames:
    update = scorer.process(frame)     # FrameUpdate: running count, the Rep that just closed, subject_found
result = scorer.finish(age=25)         # AttemptResult: valid_reps, no_counts, unclear_reps, reps, station_points …
```

`process()` does, for each frame:

1. Start the Attempt clock on the first frame. Ignore frames after `attempt_s` (60 s).
2. **Lock** onto the Subject (first frames), then **track** them.
3. Turn the Subject's keypoints into a **feature vector**.
4. Ask the **phase model** which phase the body is in, using the last second of features.
5. Feed the phase to the **Rep Segmenter**. When a Rep closes, wait a short "settle" time, then **judge** it.

`finish()` flushes the last Rep, counts verdicts, and looks up **Station Points** if an age is given.
A Rep still in progress at time-up is not counted.

The Scorer depends on two small interfaces (Python `Protocol`s), so you can swap parts without touching it:

| Interface | Meaning | Implementations |
|-----------|---------|-----------------|
| `PhaseModel.predict(window) -> phase` | "Which phase is this?" | `ThresholdPhaseModel` (rules), `OnnxPhaseModel` (learned TCN) |
| `LearnedJudge.judge(station, feats)` | Optional shadow judge | `OnnxLearnedJudge` |

Pose is a separate seam: `inference/pose.py` defines `PoseEstimator`, implemented by `OnnxPose` (and an Ultralytics
variant for training and evaluation).

### 3.3 Stage ① Setup Check (`scoring/setup_check.py`, `configs/setup_check.yaml`)

Runs **before** the Attempt. `SetupChecker.update(frame)` returns a `SetupStatus` with one fix-it message, or "ready".
It checks: exactly one large person, whole body visible, camera angle (side or diagonal), camera low, phone steady.
All checks must hold for `hold_s` seconds in a row.

### 3.4 Stage ② Pose (`inference/pose.py`, `inference/onnx_models.py`)

`OnnxPose` loads `models/pose.onnx`, letterboxes the frame to 640×640, runs ONNX Runtime and **decodes** the YOLO
output into `Detection`s (`decode_yolo_pose`). The browser does the same in `web/src/worker/`.

### 3.5 Stage ③ Subject Lock (`scoring/tracking.py`)

`SubjectLock` picks the largest, most central person once, then follows that person using box overlap (IoU,
`iou_min` in config) and a simple motion prediction. Other people are ignored. If the Subject disappears for more than
`subject_lost_s`, no Reps are judged during the gap, and the lost time is reported (`lost_ms`).

### 3.6 Features (`scoring/features.py`)

`frame_features(keypoints)` turns 17 keypoints into a short vector of angles and ratios, such as `elbow_angle`,
`body_line_angle`, `hip_knee_angle`, `torso_floor_angle`, `shoulder_above_elbow`, `elbow_knee_dist`,
`wrist_chest_dist`. Distances are divided by torso length, so how far the phone is does not matter. It uses the
**near side** of the body (the side facing the camera), because the far side is often hidden.

### 3.7 Stage ④ Rep Segmenter (`scoring/segmenter.py`)

Two parts:

- **Phase model** → one of `top`, `going_down`, `bottom`, `going_up`.
  `ThresholdPhaseModel` computes a "depth" from 0 (top) to 1 (bottom) on the driving feature (`elbow_angle` for
  push-ups, `torso_floor_angle` for sit-ups), using the `drive`, `top_below`, `bottom_above`, `move_eps`
  values in `configs/scoring.yaml`. The learned alternative is a small TCN (`train/tcn.py`).
- **`RepSegmenter`** is a state machine. A Rep **starts** when the phase leaves the start position and **ends** when
  it returns after passing `bottom`. Flickers shorter than `min_phase_frames` are smoothed away. A half-movement
  that never reached `bottom` still produces a Rep, so the judge can fail it. It is never silently ignored.

### 3.8 Stage ⑤ Rep Judge (`scoring/judge.py`, `configs/rulebook.yaml`)

`judge_rep(station, feats, rulebook, min_conf, unclear_frac)` checks every rule of the Station for one Rep.
A rule is data, not code:

```yaml
- {code: P1, reason: No lockout, feature: elbow_angle, at: top, op: lt, value: 160}
```

Read it as: "the Rep fails **P1 (No lockout)** if `elbow_angle` measured at the `top` is less than 160". `at` can be
`top`, `bottom` or `any`; `op` can be `lt`, `gt` or `outside`.

The verdict (`RepVerdict`) is one of:

| `result` | Meaning |
|----------|---------|
| `valid` | Valid Rep: no rule failed |
| `no_count` | No-count, with the No-count Reasons (codes like `P1`) and the measurements that caused them |
| `unclear` | A joint a rule needs was below `min_conf` for more than `unclear_frac` of the Rep: not judged |

In `scorer._close`, a Rep that never reached `bottom` becomes a No-count with `half_rep_reason` (`P2` for push-ups,
`S1` for sit-ups).

The **learned judge** (a small GRU) runs in **shadow mode**: its verdict is stored in `RepResult.shadow` and logged,
but never shown to the user (ADR 0003).

### 3.9 Stage ⑥ Station Points (`scoring/points.py`, `points_tables/*.json`)

`station_points(station, age, valid_reps)` finds the age group (`age_group`), looks up the points and also returns
`reps_to_next`: how many more Valid Reps earn the next point. The tables are marked `"verified": false`: check them
against the official source before presenting points as fact.

---

## 4. Configuration (`src/ippt/common/config.py`, `configs/`)

| File | What it controls |
|------|------------------|
| `configs/scoring.yaml` | Attempt length, phase-model thresholds, Subject Lock, judge confidence, half-Rep reason |
| `configs/rulebook.yaml` | The Scoring Rulebook: one line per No-count rule |
| `configs/setup_check.yaml` | Setup Check thresholds |
| `configs/gate.yaml` | Eval gate limits a model must meet to ship |
| `configs/pose/`, `segmenter/`, `judge/` | Training settings |

`config.py` loads each YAML into a **pydantic** model (`ScoringConfig`, `Rulebook`, …). A typo or a missing key fails
immediately with the name of the bad field. Use `default_scoring()` and `default_rulebook()` to load the standard files.

**Rule:** no scoring number may be written in Python or TypeScript. Add it to the YAML and read it from the config.

Runtime settings (database URL, bucket names, Cognito IDs) are different: they come from environment variables
starting with `IPPT_` (`common/settings.py`).

---

## 5. The TypeScript port (`web/src/core/`)

Every file in `scoring/` has a twin: `scorer.ts`, `features.ts`, `tracking.ts`, `segmenter.ts`, `judge.ts`,
`points.ts`, `setupCheck.ts`. Same names, same logic, same order of operations.

How they are kept equal:

1. `scripts/make_fixtures.py` builds 8 synthetic Attempts with **expected results** from the Python Scorer and writes
   them to `tests/fixtures/` and `web/src/core/__fixtures__/`.
2. `web/src/core/data/` (config, rulebook and points tables as JSON) is **generated** from the YAML and JSON files.
3. `tests/test_fixtures.py` fails if a fixture is stale or the two copies differ. `scorer.test.ts` runs the TypeScript
   Scorer on the same fixtures.

So: **change scoring in Python → port it to TypeScript → `make fixtures` → run both test suites.**
Never edit `web/src/core/data/` or `__fixtures__/` by hand. The `parity-reviewer` agent checks for drift.

---

## 6. The web app (`web/src/`)

| File | Job |
|------|-----|
| `main.tsx`, `App.tsx` | Start-up, sign-in, page switching, the Attempt flow |
| `camera.ts`, `worker/` | Camera access; a Web Worker runs the pose model with `onnxruntime-web` so the screen stays smooth |
| `core/` | The TypeScript Scorer (above) |
| `auth.ts` | Cognito sign-in with Amplify (`VITE_COGNITO_*` variables) |
| `api/` | A small typed client. `schema.d.ts` is **generated** from the API's OpenAPI file (`make openapi`) |
| `pages/` | Attempt, Result, History pages |
| `public/models/manifest.json` | Where the browser downloads `pose.onnx` from |

The browser downloads the pose model, scores live, and saves the result through the API. The clip is uploaded only if
the user opted in.

---

## 7. The API (`services/api/`)

FastAPI, wrapped by **Mangum** so AWS Lambda can run it. All routes live under `/api`.

| Route | Purpose |
|-------|---------|
| `POST /attempts` | Save an Attempt (counts are recomputed from the Reps, never trusted from the client) |
| `GET /attempts` | History, newest first, with keyset pagination |
| `GET /attempts/{id}` | One Attempt with its Reps (someone else's Attempt is a 404) |
| `POST /attempts/{id}/clip` | Returns a **presigned S3 POST** for an Attempt Clip. Refused without `consent_rescore` |
| `GET/PUT/DELETE /me` | Profile (birth year, consents). Delete removes the user's data and clips |
| `GET /health` | Liveness |

Pieces:

- `auth.py`: verifies the Cognito **JWT** (signature, issuer, audience).
- `deps.py`: FastAPI dependencies: a database session per request, the verifier, the S3 client, and `current_user`
  (creates the user row on first sign-in).
- `routers/`: one file per area.

---

## 8. The database (`src/ippt/db/`, `migrations/`)

PostgreSQL only (production is Neon). Four tables, defined in `db/models.py`:

| Table | Holds |
|-------|-------|
| `users` | Cognito subject, birth year, consent flags |
| `attempts` | One row per Attempt: Station, counts, points, camera angle, source (`live` or `rescore`), model versions |
| `reps` | One row per Rep: times, result, reasons, measurements, shadow verdict |
| `clips` | Attempt Clip location and status |

- `db/session.py`: `postgres_url()` rejects anything that is not Postgres; `make_engine()` builds a small pool.
- `db/service.py`: **`save_attempt()`**, the *only* write path for Attempts. The API and the re-score Lambda both call it,
  so counts, points and age rules are computed in one place.
- `db/schemas.py`: pydantic request/response models (the API contract).
- `migrations/`: Alembic. **A schema change needs a new revision.** Never edit `0001_initial.py`.
  The migration tutorial is in `notebooks/alembic/`.

---

## 9. The re-score Lambda (`services/rescore/handler.py`)

Triggered by an S3 upload of `clips/<user_id>/<attempt_id>.mp4` (or `.webm`):

1. Parse the key (`parse_key`) to find the user and Attempt.
2. Build the runtime once per Lambda container (`build_runtime`): load `pose.onnx`, optionally `tcn_<station>.onnx`,
   `judge.onnx` and `versions.json` from `IPPT_MODELS_DIR`. Missing optional models log a warning and fall back to the
   threshold phase model and no learned judge.
3. `score_video` (`inference/video.py`) samples about 15 fps, runs pose, feeds the Scorer.
4. `save_attempt(..., source="rescore")` stores the server result, keeping the original Attempt time.

The app can then show **live score vs server score**. A large gap is a drift signal.

---

## 10. Data, training and evaluation

| Step | Code | Command |
|------|------|---------|
| Convert Penn Action to YOLO format | `data/penn_action.py` | `make data` |
| Read RepCount rep boundaries, build phase labels | `data/repcount.py` | used by training |
| Split by video, not by frame | `data/splits.py` | used by training |
| Fine-tune the pose model | `train/pose.py` | `make train` |
| Train the Rep Segmenter (TCN) | `train/tcn.py` | `make train` |
| Train the learned judge (GRU) | `train/judge_model.py` | `dvc repro train_judge` |
| Export to ONNX | `train/export.py` | `make export` |
| Metrics (PCK, count MAE, OBO, ID switches, PSI) | `eval/metrics.py`, `eval/run.py` | `make eval` |
| Eval gate | `eval/gate.py` + `configs/gate.yaml` | `make eval` |
| Drift report | `eval/monitoring.py`, `scripts/drift_report.py` | manual |

`data/synth.py` generates fake Attempts (keypoint sequences with known answers). Tests and CI use it, because CI has no
GPU and no datasets. Experiment tracking is MLflow; data and model versions are DVC (`dvc.yaml`).

A model ships only if it passes **every** row of `configs/gate.yaml`.

---

## 11. Tests (`tests/`)

| Folder / file | Checks |
|---------------|--------|
| `test_scoring.py`, `test_segmenter.py`, `test_tracking.py`, `test_judge.py`, `test_features.py`, `test_points.py`, `test_setup_check.py` | The pipeline stages, with synthetic Attempts |
| `test_fixtures.py` | Fixtures are current; the web copy is identical |
| `api/` | API routes against a real Postgres |
| `db/` | Models and the Alembic migration (up, compare, down) |
| `test_rescore.py` | The Lambda handler end to end |
| `train/` | Training code on synthetic data (skipped when `torch` is not installed) |
| `eval/`, `data/` | Metrics, gate, dataset conversion |

`tests/conftest.py` creates a clean Postgres schema for each test run. Start it with `make db-up`.

---

## 12. Common tasks, step by step

**Change a scoring threshold** → edit `configs/*.yaml` → `make fixtures` → `make test lint web-test`.

**Add a No-count rule** → add a line in `configs/rulebook.yaml` (and its code/reason to the Station) → add the reason
code to the places that list codes (the learned judge's `REASON_CODES`, the web text) → `make fixtures` → tests.

**Change scoring logic** → change `src/ippt/scoring/…` → port to `web/src/core/…` → `make fixtures` → both test suites →
run the `parity-reviewer` agent.

**Change a database table** → edit `db/models.py` → `alembic revision --autogenerate -m "…"`, read and fix the file →
`alembic upgrade head` → tests. See `notebooks/alembic/`.

**Change an API request or response** → edit `db/schemas.py` or the router → `make openapi` → commit the regenerated
`web/src/api/` files.

**Add a Station** → config entries (`drive`, `half_rep_reason`, rulebook, setup check, points table) → features if
needed → TypeScript port → fixtures. The two-Station assumption is validated in `ScoringConfig`, so the code will tell
you what is missing.

---

## 13. Rules of the house

- Use **GLOSSARY** words in code, tests and docs (Attempt, not "session"; No-count, not "bad rep").
- No scoring thresholds in code.
- Postgres only. No SQLite, not even in tests.
- `make test lint web-test` must pass before work is called done.
- Never hand-edit generated files: `web/src/core/data/`, `__fixtures__/`, `web/src/api/schema.d.ts`.
- Do not commit raw datasets or model weights: DVC and S3 hold them.
