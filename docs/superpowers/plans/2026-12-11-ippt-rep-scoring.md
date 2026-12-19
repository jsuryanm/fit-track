# IPPT Rep Scoring Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the whole IPPT Rep Scoring system in `SPEC.md`: Python scoring core, data/training/eval pipeline, FastAPI backend, re-score Lambda, React web app with in-browser ONNX inference, AWS SAM infra and CI/CD.

**Architecture:** One deep Python module, `ippt.scoring.scorer.Scorer`, takes per-frame detections (boxes + 17 COCO keypoints) and returns Rep verdicts; it hides stages ①–⑥ behind `process(frame)` / `finish()`. Pose estimation sits outside it behind a `PoseEstimator` seam (Ultralytics adapter for training/eval, ONNX Runtime adapter for serving). The browser has a TypeScript port of the same Scorer, held to the Python one by shared fixture files generated from a deterministic synthetic-motion module.

**Tech Stack:** Python 3.12+, uv, NumPy, Pydantic v2, PyTorch, Ultralytics YOLO26-pose, ONNX Runtime, OpenCV, FastAPI, Mangum, SQLAlchemy 2.x, Alembic, psycopg 3; React + Vite + TypeScript, onnxruntime-web, aws-amplify (Auth), Vitest; AWS SAM, GitHub Actions, DVC, MLflow, Label Studio, Evidently.

**Spec:** `SPEC.md` (with `GLOSSARY.md`, `docs/adr/0001`–`0004`).

## Global Constraints

- Names follow `GLOSSARY.md`: Station, Attempt, Rep, Valid Rep, No-count, No-count Reason, Subject, Setup Check, Station Points, Attempt Clip.
- Stations: `push_up`, `sit_up` only. Attempt length 60 s.
- Phases: `top`, `going_down`, `bottom`, `going_up`. Phase flickers shorter than 3 frames are smoothed.
- Rep results: `valid`, `no_count`, `unclear`. Reason codes P1–P4, S1–S4 with the thresholds in SPEC §6, all in `configs/rulebook.yaml`.
- Joint confidence threshold 0.5 (gating and Setup Check). Setup Check must pass for 2 s.
- Subject lost > 1 s → Reps not judged until found; flagged in the result.
- Features normalised by torso length; segmenter window ≈ 1 s.
- Server re-scoring samples 15 fps; clips auto-delete after 30 days.
- Eval gate targets exactly as SPEC §9.2 (PCK +5, COCO drop ≤ 2, MAE ≤ 1.0, OBO ≥ 0.85, 0 ID switches, ≥ 20 fps, ≤ 60 s re-score, no regression).
- Repo licence AGPL-3.0 (ADR 0002). Python src layout; Loguru logging; custom exception hierarchy in `ippt.common.exceptions`.
- No GPU, datasets or AWS account in the build workspace: training, data download and deploy ship as commands that are smoke-tested on synthetic data or validated statically (`sam validate`, workflow lint), never run for real here.

## Review Focus

1. **User faces left instead of right** → scoring must be identical (near-side joints chosen by confidence, not hard-coded side). Test in Task 2 and Task 10.
2. **A second person walks through mid-Attempt** → no extra Reps, no ID switch on the Subject. Test in Task 7 and Task 10.
3. **Key joints low-confidence for a Rep** (baggy clothes, dark room) → Rep is `unclear`, never guessed valid/no-count. Test in Task 5.
4. **Half-Rep that never reaches the bottom** → still produces a Rep event judged `no_count` (P2 / S1), not silently skipped. Test in Task 6 and Task 10.
5. **Time-up in the middle of a Rep** → the unfinished Rep is not counted. Test in Task 10.

---

### Task 1: Repo skeleton and tooling

**Files:** Create `pyproject.toml`, `Makefile`, `AGENTS.md`, `README.md` (stub), `LICENSE`, `.gitignore`, `.pre-commit-config.yaml`, `src/ippt/__init__.py`, `src/ippt/exceptions.py`, `src/ippt/settings.py`, `src/ippt/log.py`, `tests/test_smoke.py`.

**Interfaces — Produces:** `IpptError` base, with `ConfigError`, `ModelError`, `DataError`, `AuthError`; `Settings` (pydantic-settings: `database_url`, `cognito_region`, `cognito_user_pool_id`, `cognito_client_id`, `clips_bucket`, `models_bucket`); `get_logger(name)`.

- [ ] Write `tests/test_smoke.py::test_package_imports` (imports `ippt`, checks `ippt.__version__`). Run `uv run pytest` → FAIL.
- [ ] Create the files. Dependency groups: core (`numpy`, `pydantic`, `pydantic-settings`, `pyyaml`, `loguru`), `train` (`torch`, `ultralytics`, `opencv-python-headless`, `onnx`, `onnxruntime`, `mlflow`, `dvc[s3]`, `scikit-learn`, `evidently`), `api` (`fastapi`, `mangum`, `sqlalchemy`, `alembic`, `psycopg[binary]`, `pyjwt[crypto]`, `boto3`, `httpx`), `dev` (`pytest`, `ruff`, `mypy`). Makefile targets: `test lint fixtures data train eval export rescore-local deploy retrain`.
- [ ] `AGENTS.md`: written per writing-for-agents — pointers to SPEC/GLOSSARY/ADRs, the one test command, the Scorer seam, the "update both Python and TS scorer + run `make fixtures`" rule.
- [ ] `uv run pytest` → PASS; `uv run ruff check` → clean. Commit `chore: repo skeleton`.

### Task 2: Keypoints and features

**Files:** Create `src/ippt/keypoints.py`, `src/ippt/features.py`; test `tests/test_features.py`.

**Interfaces — Produces:** `KP` (COCO index constants: `NOSE=0 … R_ANKLE=16`); `Detection(box: np.ndarray[4], keypoints: np.ndarray[17,3], score: float, track_id: int | None)`; `Frame(t_ms: int, detections: list[Detection])`; `angle(a, b, c) -> float` (degrees at b); `FEATURE_NAMES: tuple[str, ...]`; `frame_features(kp: np.ndarray[17,3]) -> np.ndarray[len(FEATURE_NAMES)]`; `near_side(kp) -> Literal["left","right"]` (side with higher mean confidence over shoulder/elbow/wrist/hip/knee/ankle).

Features, in order: `elbow_angle`, `body_line_angle` (shoulder–hip–ankle), `hip_knee_angle` (hip–knee–ankle), `torso_floor_angle`, `shoulder_minus_wrist_y` (÷ torso), `elbow_knee_dist` (÷ torso), `wrist_chest_dist` (÷ torso), `conf_min` (min confidence of joints used), all from the near side.

- [ ] Tests: `test_angle_right_angle` (90.0 ± 1e-6), `test_features_scale_invariant` (same pose ×2 scale → equal features), `test_features_mirror_invariant` (pose mirrored left↔right with far side low-confidence → equal features), `test_near_side_picks_confident_side`. Run → FAIL.
- [ ] Implement. Run → PASS. Commit.

### Task 3: Config models

**Files:** Create `src/ippt/config.py`, `configs/rulebook.yaml`, `configs/setup_check.yaml`, `configs/scoring.yaml`; test `tests/test_config.py`.

**Interfaces — Produces:** `Station = Literal["push_up","sit_up"]`; `Rule(code: str, reason: str, feature: str, at: Literal["top","bottom","any"], op: Literal["lt","gt","outside"], value: float | tuple[float,float])` — a Rep **fails** the rule when the measured value satisfies `op value`; `Rulebook(push_up: list[Rule], sit_up: list[Rule])`; `SetupCheckConfig(min_conf=0.5, hold_s=2.0, max_shoulder_sep=…, …)`; `ScoringConfig(attempt_s=60, min_phase_frames=3, subject_lost_s=1.0, window_s=1.0)`; `load_yaml(path, model_cls) -> model` raising `ConfigError` with the offending field.

Rulebook values (SPEC §6): P1 `elbow_angle` top lt 160; P2 `elbow_angle` bottom gt 90; P3 `body_line_angle` any lt 165; P4 `hip_knee_angle` any lt 155; S1 `elbow_knee_dist` bottom gt 0.15; S2 `wrist_chest_dist` any gt 0.25; S3 `torso_floor_angle` top gt 30; S4 `hip_knee_angle` any outside (70,110). (P2's "or shoulder not lowered to elbow height" is the second rule `P2` on `shoulder_minus_wrist_y`; either failing gives P2.)

- [ ] Tests: `test_shipped_configs_load`, `test_unknown_feature_rejected` (rule naming a feature not in `FEATURE_NAMES` → `ConfigError`), `test_outside_needs_pair`. Run → FAIL → implement → PASS. Commit.

### Task 4: Synthetic motion generator

**Files:** Create `src/ippt/synth.py`; test `tests/test_synth.py`.

**Interfaces — Produces:** `synth_attempt(station, reps: list[RepSpec], fps=30, facing="right", seed=0, extra_person: bool=False, low_conf_reps: set[int]=set()) -> list[Frame]`; `RepSpec(fault: str | None = None, duration_s: float = 1.6, depth: float = 1.0)` where `fault` is a reason code (e.g. `"P1"`) and `depth < 1` makes a half-Rep. Deterministic for a seed. Builds a 2D stick figure from joint angles (side view), adds keypoint noise σ = 0.005 × torso.

- [ ] Tests: `test_deterministic`, `test_clean_pushup_angles_reach_targets` (min elbow < 80°, max > 165°), `test_fault_P1_caps_lockout` (max elbow < 150°). → FAIL → implement → PASS. Commit.

### Task 5: Rules judge

**Files:** Create `src/ippt/judge.py`; test `tests/test_judge.py`.

**Interfaces — Consumes:** `Rulebook`, `FEATURE_NAMES`. **Produces:** `RepVerdict(result: Literal["valid","no_count","unclear"], reasons: list[str], measurements: dict[str,float], judge: Literal["rules","learned"])`; `judge_rep(station, feats: np.ndarray[T,F], phases: list[str], rulebook, min_conf=0.5) -> RepVerdict`. Measurement at `top` = value at the frame of max elbow (push-up) / min torso angle (sit-up) among `top` frames; `bottom` likewise; `any` = worst value over the Rep. `unclear` when `conf_min` < `min_conf` on more than half of the Rep's frames.

- [ ] Tests (fed from `synth`): clean push-up → `valid`; each of P1–P4, S1–S4 fault → `no_count` with exactly that code; two faults → both codes; `low_conf_reps` → `unclear`. → FAIL → implement → PASS. Commit.

### Task 6: Phase models and Rep segmenter

**Files:** Create `src/ippt/segmenter.py`; test `tests/test_segmenter.py`.

**Interfaces — Produces:** `PhaseModel` protocol `predict(window: np.ndarray[T,F]) -> str` (phase of the last frame); `ThresholdPhaseModel(station)` (angle hysteresis baseline: push-up on `elbow_angle`, sit-up on `torso_floor_angle`); `OnnxPhaseModel(path)`; `RepSegmenter(station, min_phase_frames=3)` with `update(t_ms, phase) -> RepSpan | None` and `RepSpan(start_ms, end_ms, start_idx, end_idx, reached_bottom: bool)`. A Rep closes when the phase returns to the start position after leaving it; `reached_bottom=False` for half-Reps.

- [ ] Tests: 10 clean synth push-ups → 10 spans; 2-frame flicker → no extra span; half-Rep (`depth=0.5`) → span with `reached_bottom=False`; same for sit-ups. → FAIL → implement → PASS. Commit.

### Task 7: Subject Lock

**Files:** Create `src/ippt/tracking.py`; test `tests/test_tracking.py`.

**Interfaces — Produces:** `SubjectLock(lost_s=1.0)` with `lock(frame) -> bool` (largest, most central detection; `False` if none), `update(frame) -> Detection | None`. Uses `track_id` when detections carry one (ByteTrack on server); otherwise constant-velocity box prediction + IoU ≥ 0.3 matching. Exposes `lost_ms_total`.

- [ ] Tests: `test_ignores_walker` (synth `extra_person=True` crossing in front of the Subject's box edge → Subject keypoints unchanged every frame); `test_uses_track_ids`; `test_lost_then_recovered` (Subject missing 1.5 s → `None` then recovered, `lost_ms_total ≈ 1500`). → FAIL → implement → PASS. Commit.

### Task 8: Setup Check

**Files:** Create `src/ippt/setup_check.py`; test `tests/test_setup_check.py`.

**Interfaces — Produces:** `SetupChecker(station, cfg)` with `update(frame) -> SetupStatus(passed: bool, message: str | None)`. Checks in SPEC §5 ① order (one person, whole body, angle, low camera, steady); `passed` only after all hold for `hold_s`. Messages are the exact strings in SPEC §5 ①.

- [ ] Tests: good synth start pose 2.1 s → passed; feet cropped (ankle conf 0) → whole-body message; two large people → one-person message. → FAIL → implement → PASS. Commit.

### Task 9: Station Points

**Files:** Create `src/ippt/points.py`, `src/ippt/points_tables/push_up.json`, `src/ippt/points_tables/sit_up.json`; test `tests/test_points.py`.

**Interfaces — Produces:** `age_group(age: int) -> int`; `station_points(station, age: int, valid_reps: int) -> PointsResult(points: int, reps_to_next: int | None)`. Tables: official IPPT tables (max 25 points per Station, age groups per NS Portal), each file carrying `source_url` and `retrieved` fields. If a verified source can't be fetched in the build workspace, the file is marked `"verified": false` and the README says to check it.

- [ ] Tests: 0 reps → 0 points; reps above the top row → 25 and `reps_to_next=None`; boundary row values; age-group edges. → FAIL → implement → PASS. Commit.

### Task 10: Scorer (the deep module) and parity fixtures

**Files:** Create `src/ippt/scoring.py`, `scripts/make_fixtures.py`, `tests/fixtures/*.json`; test `tests/test_scoring.py`.

**Interfaces — Consumes:** Tasks 2–9. **Produces:** `Scorer(station, phase_model: PhaseModel, rulebook, scoring_cfg, learned_judge: LearnedJudge | None = None)` with `process(frame) -> FrameUpdate(count: int, last_rep: RepResult | None, subject_found: bool)` and `finish(age: int | None) -> AttemptResult(station, valid_reps, no_counts, unclear_reps, reps: list[RepResult], station_points: int | None, reps_to_next: int | None, lost_ms: int)`; `RepResult(index, start_ms, end_ms, verdict: RepVerdict, shadow: RepVerdict | None)`. The Scorer begins timing at the first `process` call and ignores frames after `attempt_s`.

- [ ] Tests: mixed synth Attempt (8 clean + P1 + P3) → 8 valid, 2 no-count with the right codes; facing left gives the same result; walker gives the same result; half-Rep → no_count P2; time-up mid-Rep → unfinished Rep absent; shadow judge result stored but not counted. → FAIL → implement → PASS.
- [ ] `scripts/make_fixtures.py` writes ~8 fixtures (frames + expected `AttemptResult`) to `tests/fixtures/` and `web/src/core/__fixtures__/`; `make fixtures`. Commit.

### Task 11: Pose adapters and video scoring

**Files:** Create `src/ippt/pose.py`, `src/ippt/video.py`; test `tests/test_video.py`.

**Interfaces — Produces:** `PoseEstimator` protocol `__call__(image: np.ndarray) -> list[Detection]`; `UltralyticsPose(weights, track=True)` (uses `model.track(..., tracker="bytetrack.yaml", persist=True)`); `OnnxPose(path, imgsz=640)` (letterbox, run, decode YOLO26 NMS-free output `[N, 6 + 17*3]`); `score_video(path, station, pose, scorer_factory, sample_fps=15, age=None) -> AttemptResult`.

- [ ] Tests (no real model): `score_video` with a fake `PoseEstimator` that replays synth frames over a blank generated video → expected counts; `OnnxPose` decode on a hand-built output tensor. → FAIL → implement → PASS. Commit.

### Task 12: Data preparation

**Files:** Create `src/ippt/data/penn_action.py`, `src/ippt/data/repcount.py`, `src/ippt/data/frames.py`, `src/ippt/data/splits.py`, `src/ippt/labeling/teacher.py`, `src/ippt/labeling/label_studio.py`, `src/ippt/labeling/agreement.py`, `data/LICENSES.md`; tests `tests/data/*`.

**Interfaces — Produces:** `penn_to_coco(joints13: np.ndarray[13,3]) -> np.ndarray[17,3]` (head→nose, eyes/ears visibility 0); `convert_penn_action(root, out, actions=("push_ups","sit_ups"))` → YOLO-pose dataset dir + `data.yaml`; `load_repcount(csv, classes=("push_up","situp")) -> list[RepCountClip(video, reps: list[tuple[int,int]])]`; `phase_labels(feats, reps, station) -> list[str]`; `split_by_group(items, key, ratios=(0.7,0.15,0.15), seed=0)`; `teacher_label(frames_dir, weights, out)`; Label Studio JSON export/import for keypoints and Rep labels; `cohen_kappa(a, b) -> float`.

- [ ] Tests on tiny hand-made files: Penn `.mat`-equivalent dict → YOLO label lines; RepCount CSV row with `L1..Ln` → rep spans; phase labels on synth; split never puts one group in two splits; kappa on known values. → FAIL → implement → PASS. Commit.

### Task 13: Training and export

**Files:** Create `src/ippt/train/pose.py`, `src/ippt/train/tcn.py`, `src/ippt/train/judge_model.py`, `src/ippt/train/export.py`, `configs/pose/yolo26n.yaml`, `configs/segmenter/tcn.yaml`, `configs/judge/gru.yaml`, `dvc.yaml`; tests `tests/train/*`.

**Interfaces — Produces:** `train_pose(cfg) -> Path` (Ultralytics `YOLO(base).train(**cfg)`, MLflow logging); `TCN(n_features, n_classes=4)` (PyTorch, causal 1D convs, ~100k params); `train_tcn(cfg) -> Path`; `JudgeNet(n_features, n_reasons)`; `train_judge(cfg) -> Path`; `export_onnx(model, sample, path)`; `OnnxLearnedJudge(path)` implementing `LearnedJudge` used by Task 10.

- [ ] Tests (CPU, synthetic): `train_tcn` on synth data for 3 epochs → loss decreases and ONNX export loads in onnxruntime with matching outputs (atol 1e-4); `OnnxPhaseModel` on the export agrees with torch; `JudgeNet` same. → FAIL → implement → PASS. Commit.

### Task 14: Evaluation and eval gate

**Files:** Create `src/ippt/eval/metrics.py`, `src/ippt/eval/gate.py`, `src/ippt/eval/run.py`, `src/ippt/eval/e1.py`, `configs/gate.yaml`; tests `tests/eval/*`.

**Interfaces — Produces:** `pck(pred, gt, torso, thr=0.1)`, `count_mae(pred, gt)`, `obo(pred, gt)`, `per_reason_prf(pred, gt, codes)`, `bland_altman(a, b) -> (bias, lo, hi)`; `GateTargets` (SPEC §9.2 values); `check_gate(candidate: dict, baseline: dict, production: dict | None, targets) -> GateResult(passed, rows)`; CLI `python -m ippt.eval.run --model … --out metrics.json` and `python -m ippt.eval.gate metrics.json` (exit 1 on fail, Markdown table to stdout for the PR comment).

- [ ] Tests: metric values on known arrays; gate fails on each target individually; regression vs production fails. → FAIL → implement → PASS. Commit.

### Task 15: Database layer

**Files:** Create `src/ippt/db/models.py`, `src/ippt/db/session.py`, `src/ippt/schemas.py`, `alembic.ini`, `migrations/env.py`, `migrations/versions/0001_initial.py`; test `tests/db/test_models.py`.

**Interfaces — Produces:** SQLAlchemy models `User`, `Attempt`, `Rep`, `Clip` (SPEC §11 ER diagram; JSON columns use `JSON().with_variant(JSONB, "postgresql")` so tests run on SQLite); `make_engine(url)` (`pool_size=1`, `pool_pre_ping=True` for Postgres); `session_scope()`; Pydantic schemas `UserOut`, `UserUpdate`, `RepIn`, `AttemptCreate`, `AttemptOut`, `AttemptSummary`, `AttemptDetail`, `Page[T]`, `ClipRequest`, `PresignedUpload`, `Health`; `save_attempt(session, user, AttemptResult | AttemptCreate) -> Attempt` used by both API and re-score.

- [ ] Tests on SQLite: create user + attempt + reps; cascade delete; Alembic `upgrade head` on SQLite. → FAIL → implement → PASS. Commit.

### Task 16: FastAPI app

**Files:** Create `services/api/main.py`, `services/api/auth.py`, `services/api/deps.py`, `services/api/routers/{me,attempts,clips,health}.py`, `services/api/Dockerfile`; tests `tests/api/*`.

**Interfaces — Consumes:** Task 15. **Produces:** `app` (FastAPI, `root_path="/api"`), `handler = Mangum(app)`; `current_user` dependency (verifies Cognito JWT against JWKS, creates the `User` row on first call); endpoints exactly as SPEC §11 API table; `scripts/export_openapi.py` → `web/src/api/openapi.json`.

- [ ] Tests with `TestClient`, SQLite and an overridden `current_user`: full CRUD flow; another user's attempt → 404; invalid body → 422; `DELETE /me` cascades; `POST /attempts` computes Station Points server-side; JWT verify accepts a token signed by a test key and rejects a wrong audience. → FAIL → implement → PASS. Commit.

### Task 17: Re-score Lambda

**Files:** Create `services/rescore/handler.py`, `services/rescore/Dockerfile`; test `tests/test_rescore.py`.

**Interfaces — Produces:** `handler(event, context)` for S3 `ObjectCreated`: parse key `clips/<user_id>/<attempt_id>.webm`, download to `/tmp`, `score_video(..., OnnxPose, sample_fps=15)`, save with `source="rescore"`, mark `Clip.status="rescored"`, emit CloudWatch EMF metrics (`live_vs_server_gap`, `mean_keypoint_conf`).

- [ ] Tests with a fake S3 client and fake pose: event → rescore attempt saved, clip status updated, EMF line logged. → FAIL → implement → PASS. Commit.

### Task 18: Web core (TypeScript Scorer port)

**Files:** Create `web/package.json`, `web/tsconfig.json`, `web/vite.config.ts`, `web/src/core/{keypoints,features,config,judge,segmenter,tracking,setupCheck,points,scorer}.ts`, `web/src/core/scorer.test.ts`.

**Interfaces — Produces:** TS mirrors of Tasks 2–10 with the same names in camelCase; `Scorer.process(frame)`, `Scorer.finish(age)`. Rulebook and tables imported from the same YAML/JSON (copied at build by `make fixtures`).

- [ ] `scorer.test.ts`: for every fixture in `src/core/__fixtures__/`, TS result equals the Python expected result. `npm test` → FAIL → implement → PASS. Commit.

### Task 19: Web app

**Files:** Create `web/index.html`, `web/src/main.tsx`, `web/src/App.tsx`, `web/src/pages/{SignIn,Station,Setup,Attempt,Result,History}.tsx`, `web/src/worker/inference.worker.ts`, `web/src/worker/onnxPose.ts`, `web/src/api/client.ts`, `web/src/auth.ts`, `web/public/manifest.webmanifest`; tests `web/src/**/*.test.ts(x)`.

**Interfaces — Consumes:** Task 18 core, Task 16 OpenAPI types. **Produces:** PWA flow from SPEC §3: sign-in (Amplify Auth/Cognito) → pick Station → Setup Check with fix messages → 3-2-1 → 60 s Attempt with skeleton overlay, counter and reason chip → Result (Valid Reps, No-counts by reason, Station Points, reps to next) → opt-in upload with two consent toggles → History. Worker: onnxruntime-web, WebGPU → WASM fallback, lowers input size under 15 fps. Models loaded from `models/manifest.json`.

- [ ] Tests: `onnxPose` decode matches Python decode on the shared tensor fixture; Result page renders reasons for a fixture `AttemptResult`; API client attaches the JWT. `npm test` and `npm run build` → PASS. Commit.

### Task 20: Infra, CI/CD, MLOps wiring

**Files:** Create `infra/template.yaml`, `infra/samconfig.toml`, `.github/workflows/{ci,eval,deploy,model-release}.yml`, `src/ippt/monitoring.py`, `scripts/drift_report.py`, `scripts/retrain.sh`, `dvc.yaml` (finish), `docker-compose.labelstudio.yml`.

**Interfaces — Produces:** SAM stack: web bucket + CloudFront (OAC), models bucket, clips bucket (30-day lifecycle, S3 → rescore trigger), Cognito user pool + client, HTTP API → API Lambda (image), rescore Lambda (image), SSM SecureString `/ippt/database_url`, CloudWatch alarms on the drift metrics, AWS Budget $1. `emit_metrics(attempt) -> str` (EMF JSON) used by API and re-score.

- [ ] Checks: `sam validate --lint` (if SAM CLI installs) or `cfn-lint`; `actionlint` on workflows; `dvc` stage graph parses (`dvc dag`). Commit.

### Task 21: README and final verification

**Files:** Write `README.md` (what it is, demo placeholder, architecture diagram, results tables to fill, quick start, how to train/eval/deploy on your machine, honest limits), update `AGENTS.md`.

- [ ] Run everything: `uv run pytest`, `uv run ruff check`, `uv run mypy src`, `cd web && npm test && npm run build`. All green. Zip the repo with history. Commit.
