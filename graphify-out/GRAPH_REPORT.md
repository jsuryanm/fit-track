# Graph Report - ippt-rep-scoring  (2026-12-17)

## Corpus Check
- 166 files · ~56,856 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 209 file(s) not represented in the graph (top: .Identifier 196, (none) 8, .ini 1)

## Summary
- 1182 nodes · 2748 edges · 91 communities (74 shown, 17 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 315 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `628a87cc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_api.py
- deps.py
- cli.py
- default_rulebook
- App.tsx
- test_data_prep.py
- numpy
- package.json
- test_rescore.py
- synth_attempt
- scorer.ts
- keypoints.ts
- test_models.py
- segmenter.py
- frame_features
- SPEC.md
- scorer.py
- Frame
- json
- config.py
- schemas.py
- test_monitoring.py
- keypoints.py
- build_runtime
- Review Focus
- User
- run.py
- points.py
- Attempt.tsx
- Detection
- IPPT Rep Scoring — Project Spec
- Frame
- ModelError
- test_video.py
- compilerOptions
- test_setup_check.py
- judge_rep
- ndarray
- SubjectLock
- config.ts
- make_engine
- make_fixtures.py
- setupCheck.test.ts
- features.ts
- load_yaml
- metrics.py
- ThresholdPhaseModel
- AuthError
- decode_yolo_pose
- test_run_e1.py
- pytest
- IPPT Rep Scoring
- AGENTS.md
- test_synth.py
- test_tracking.py
- 12. MLOps
- 15. Frameworks
- 5. The scoring pipeline, stage by stage
- FakeCapture
- schema.d.ts
- CLAUDE.md
- 11. Backend and AWS
- 8. Training
- 9. Evaluation and targets
- auth_error
- 1. Problem and goals
- 7. Data
- test_phase_labels_follow_the_rep_shape
- run
- pose
- 10. Inference
- 6. Scoring Rulebook
- per_reason_prf
- teacher_label
- synth_reps
- LICENSES.md
- retrain.sh
- ippt

## God Nodes (most connected - your core abstractions)
1. `synth_attempt()` - 55 edges
2. `Detection` - 42 edges
3. `RepSpec` - 35 edges
4. `Scorer` - 34 edges
5. `Frame` - 28 edges
6. `IPPT Rep Scoring — Project Spec` - 24 edges
7. `User` - 22 edges
8. `frame_features()` - 22 edges
9. `Review Focus` - 22 edges
10. `default_rulebook()` - 21 edges

## Surprising Connections (you probably didn't know these)
- `Where code lives (`src/ippt/`)` --references--> `save_attempt()`  [INFERRED]
  AGENTS.md → src/ippt/db/service.py
- `Architecture (the parts spanning many files)` --references--> `score_video()`  [INFERRED]
  CLAUDE.md → src/ippt/inference/video.py
- `Task 1: Repo skeleton and tooling` --references--> `train()`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → tests/train/test_train_export.py
- `Task 1: Repo skeleton and tooling` --references--> `ConfigError`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/common/exceptions.py
- `Task 1: Repo skeleton and tooling` --references--> `ModelError`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/common/exceptions.py

## Import Cycles
- None detected.

## Communities (91 total, 17 thin omitted)

### Community 0 - "test_api.py"
Cohesion: 0.07
Nodes (32): BaseSettings, cryptography_hazmat_primitives_asymmetric, fastapi_testclient, jwt, Verify Cognito ID tokens (RS256, checked against the user pool's published…, Verifier, Settings, client() (+24 more)

### Community 1 - "deps.py"
Cohesion: 0.08
Nodes (36): contextlib, delete, fastapi, fastapi_responses, fastapi_security, functools, mangum, put (+28 more)

### Community 2 - "cli.py"
Cohesion: 0.07
Nodes (35): Task 13: Training and export, Module, main(), Command line entry points used by the Makefile and dvc.yaml: `python -m…, export_onnx(), Path, Tensor, Export to ONNX with a dynamic batch axis (and a dynamic time axis for per-frame… (+27 more)

### Community 3 - "default_rulebook"
Cohesion: 0.08
Nodes (34): argparse, base64, gpu_mib(), main(), Try the VLM teacher on one clip: `python scripts/vlm_smoke.py clip.mp4 push_up…, default_rulebook(), _data_url(), disagree() (+26 more)

### Community 4 - "App.tsx"
Cohesion: 0.09
Nodes (25): aws-amplify, react-dom, ref_schema, Api, createApi(), S, uploadClip(), AttemptCreate (+17 more)

### Community 5 - "test_data_prep.py"
Cohesion: 0.08
Nodes (30): collections, collections_abc, random, scipy_io, DataError, A dataset file is missing or doesn't match the expected format., convert_penn_action(), penn_label_to_yolo_lines() (+22 more)

### Community 6 - "numpy"
Cohesion: 0.12
Nodes (23): loguru, numpy, onnxruntime, os, pathlib, pydantic, Write the API's OpenAPI schema for the web app's generated TypeScript types…, get_logger() (+15 more)

### Community 7 - "package.json"
Cohesion: 0.06
Nodes (31): onnxruntime-web, openapi-typescript, @types/node, @types/react, @types/react-dom, typescript, vite, @vitejs/plugin-react (+23 more)

### Community 8 - "test_rescore.py"
Cohesion: 0.12
Nodes (28): datetime, DeclarativeBase, handler(), parse_key(), UUID, Re-score Lambda: an opt-in clip lands in S3 → score it on the server → store it…, `clips/<user_id>/<attempt_id>.webm` → (user_id, attempt_id); None for any other…, shutil (+20 more)

### Community 9 - "synth_attempt"
Cohesion: 0.16
Nodes (29): default_scoring(), id_switches(), Frames where Subject Lock follows someone other than the true Subject (losing…, _drive_range(), Frames for an Attempt: hold the start position, do each Rep, hold again., RepSpec, synth_attempt(), test_evaluate_counts_reports_mae_obo_and_time() (+21 more)

### Community 10 - "scorer.ts"
Cohesion: 0.13
Nodes (15): ScoringConfig, Station, LearnedJudge, RepVerdict, FrameUpdate, HALF_REP_REASON, RepResult, Scorer (+7 more)

### Community 11 - "keypoints.ts"
Cohesion: 0.12
Nodes (14): ref_node_fs, ref_node_path, vitest, web_src_core_data_scoring, frameFromJson(), dir, expectClose(), names (+6 more)

### Community 12 - "test_models.py"
Cohesion: 0.19
Nodes (20): alembic_autogenerate, alembic_config, alembic_migration, AttemptCreate, Rep, datetime, Session, Save an Attempt. One function for the live API and the re-score Lambda, so both… (+12 more)

### Community 13 - "segmenter.py"
Cohesion: 0.12
Nodes (16): csv, dataclasses, load_repcount(), Path, RepCount: per-video Rep spans (annotation.csv) and per-frame phase labels for…, Read annotation.csv: columns name, class, count, L1, L2, ...; L pairs are Rep…, RepCountClip, Stage ④: find where each Rep starts and ends. A PhaseModel labels the latest… (+8 more)

### Community 14 - "frame_features"
Cohesion: 0.16
Nodes (22): Task 2: Keypoints and features, KP, COCO-17 keypoint indices., angle(), frame_features(), near_side(), ndarray, Angle at b, in degrees, between b->a and b->c. (+14 more)

### Community 15 - "SPEC.md"
Cohesion: 0.09
Nodes (16): Consequences, Considered Options, Real-time scoring runs on the user's device; AWS only runs always-free services, Considered Options, Fine-tune and ship Ultralytics YOLO26-pose, accepting AGPL-3.0, Considered Options, Rules judge No-count Reasons in production; a learned judge replaces them only after beating them in shadow mode, Consequences (+8 more)

### Community 16 - "scorer.py"
Cohesion: 0.16
Nodes (12): ScoringConfig, Score a recorded Attempt Clip: read frames, run pose, feed the Scorer., LearnedJudge, Protocol, RepVerdict, FrameUpdate, The Scorer: the one deep module. Frames in, Valid Reps and Station Points out.…, End the Attempt. A Rep still in progress at time-up is not counted. (+4 more)

### Community 17 - "Frame"
Cohesion: 0.18
Nodes (11): SetupCheckConfig, area(), Detection, Frame, BODY_PAIRS, Check, MESSAGES, SetupChecker (+3 more)

### Community 18 - "json"
Cohesion: 0.14
Nodes (17): Task 14: Evaluation and eval gate, json, check_gate(), row(), GateResult, GateRow, GateTargets, main() (+9 more)

### Community 19 - "config.py"
Cohesion: 0.14
Nodes (13): field_validator, model_validator, re, BaseModel, Typed configs loaded from configs/*.yaml. A bad file fails at load time, naming…, A Rep fails this rule when the feature measured `at` the given moment satisfies…, Rule, Rulebook (+5 more)

### Community 20 - "schemas.py"
Cohesion: 0.23
Nodes (19): Task 15: Database layer, post, Session, UUID, request_clip_upload(), API (FastAPI), AttemptDetail, AttemptOut (+11 more)

### Community 21 - "test_monitoring.py"
Cohesion: 0.13
Nodes (15): main(), Compare reference metrics to recent production metrics: `python…, drift_report(), psi(), ndarray, Drift report: PSI (> 0.25) and a two-sample KS test (p < 0.01) per feature.…, Population Stability Index over reference-quantile bins., Compare each feature present in both; `drifted` lists features past either… (+7 more)

### Community 22 - "keypoints.py"
Cohesion: 0.14
Nodes (17): Per-frame pose data: COCO-17 keypoint indices, a Detection, and a Frame., extract_frames(), Path, keypoints_from_export(), ndarray, Label Studio JSON: pre-annotate keypoints with teacher predictions, read…, Import tasks: one per image, pre-filled with the largest person's keypoints., Corrected keypoints per image as [17, 3] (x, y, 1 = labelled by a person, 0 =… (+9 more)

### Community 23 - "build_runtime"
Cohesion: 0.15
Nodes (14): InferenceSession, build_runtime(), scorer(), (s3 client, pose factory, scorer factory(station), model_versions) from the…, OnnxLearnedJudge, OnnxPhaseModel, ndarray, Path (+6 more)

### Community 24 - "Review Focus"
Cohesion: 0.12
Nodes (15): Global Constraints, IPPT Rep Scoring Implementation Plan, Review Focus, Task 10: Scorer (the deep module) and parity fixtures, Task 11: Pose adapters and video scoring, Task 12: Data preparation, Task 17: Re-score Lambda, Task 18: Web core (TypeScript Scorer port) (+7 more)

### Community 25 - "User"
Cohesion: 0.21
Nodes (16): Task 16: FastAPI app, HTTPAuthorizationCredentials, current_user(), Session, The signed-in User; created on their first request., create_attempt(), _decode(), _encode() (+8 more)

### Community 26 - "run.py"
Cohesion: 0.20
Nodes (16): pck(), PCK@thr in percent: share of visible joints within `thr` × torso length of the…, evaluate_counts(), evaluate_pose_pck(), load_yolo_pose_samples(), main(), ndarray, Path (+8 more)

### Community 27 - "points.py"
Cohesion: 0.21
Nodes (14): importlib, age_group(), load_table(), PointsResult, Stage ⑦: convert Valid Reps to Station Points using the IPPT table for the…, Index of the age group (0 = up to 21 ... last = 60 and above) in the tables., station_points(), parametrize (+6 more)

### Community 28 - "Attempt.tsx"
Cohesion: 0.24
Nodes (9): react, CameraPose, loopFrames(), defaultRulebook(), defaultScoring(), AttemptPage(), SetupPage(), EDGES (+1 more)

### Community 29 - "Detection"
Cohesion: 0.16
Nodes (7): ConfidenceMeter, ndarray, Wraps a PoseEstimator and records the Subject's mean keypoint confidence per…, Detection, One person in one frame. Coordinates are pixels or normalised; only ratios are…, ReplayPose, ReplayPose

### Community 30 - "IPPT Rep Scoring — Project Spec"
Cohesion: 0.14
Nodes (14): 13. Privacy and security, 14. Repository layout, 16. Milestones, 17. Risks and honest limits, 18. Future: agentic coach, 19. How this maps to CV engineer job descriptions, 20. Decision log, 2. Scope: v1 and v1.1 (+6 more)

### Community 31 - "Frame"
Cohesion: 0.26
Nodes (7): SetupCheckConfig, Frame, ndarray, Stage ①: can we score from this camera? (SPEC §5 ①) Five checks run on the pose…, Shoulder-midpoint → hip-midpoint vector in pixels., SetupChecker, SetupStatus

### Community 32 - "ModelError"
Cohesion: 0.24
Nodes (9): ModelError, A model file can't be loaded or returns output of the wrong shape., make_pose(), _arr(), OnnxPose, Path, Stage ②: pose adapters. Each turns an image into Detections (box + 17 COCO…, UltralyticsPose (+1 more)

### Community 33 - "test_video.py"
Cohesion: 0.24
Nodes (11): Path, score_video(), blank_video(), factory(), parametrize, A fake PoseEstimator: ignores the image and replays synth detections, one frame…, ReplayPose, test_score_video_counts_reps_from_replayed_poses() (+3 more)

### Community 34 - "compilerOptions"
Cohesion: 0.14
Nodes (13): compilerOptions, esModuleInterop, jsx, lib, module, moduleResolution, noUncheckedIndexedAccess, resolveJsonModule (+5 more)

### Community 35 - "test_setup_check.py"
Cohesion: 0.27
Nodes (12): copy, parametrize, _run(), test_cropped_feet_gives_whole_body_message(), test_front_on_camera_gives_angle_message(), test_good_start_pose_passes_after_hold(), test_no_one_in_frame_gives_one_person_message(), test_not_passed_before_hold() (+4 more)

### Community 36 - "judge_rep"
Cohesion: 0.29
Nodes (11): judge_rep(), _measure(), ndarray, Judge one Rep from its per-frame features ([T, len(FEATURE_NAMES)]). Frames…, parametrize, rep_feats(), test_clean_rep_is_valid(), test_each_fault_gives_exactly_its_reason() (+3 more)

### Community 37 - "ndarray"
Cohesion: 0.17
Nodes (13): _box(), _circle_intersections(), _keypoints(), _mirror(), _pushup_pose(), ndarray, A standing person crossing in front of the camera over 2 s., Both intersection points of two circles (or the closest point twice if they… (+5 more)

### Community 38 - "SubjectLock"
Cohesion: 0.21
Nodes (6): _iou(), ndarray, Stage ③: keep following the same person (the Subject) while others walk through…, Pick the largest, most central person as the Subject., The Subject's Detection in this frame, or None while they are out of view., SubjectLock

### Community 39 - "config.ts"
Cohesion: 0.24
Nodes (11): Rule, ruleFails(), web_src_core_data_rulebook, web_src_core_data_setup_check, argmax(), argmin(), DRIVE, judgeRep() (+3 more)

### Community 40 - "make_engine"
Cohesion: 0.17
Nodes (7): alembic, Engine, run(), sqlalchemy_dialects_postgresql, make_engine(), Postgres: one pooled connection per Lambda container (Neon's pooler does the…, test_alembic_upgrade_head_matches_models()

### Community 41 - "make_fixtures.py"
Cohesion: 0.21
Nodes (10): build(), main(), onnx_pose_fixture(), Write Python→TypeScript parity fixtures: synthetic Attempt frames plus the…, Config and points tables for the TypeScript port, as JSON (one source of truth:…, A hand-built YOLO26-pose output [1, 6, 57] and what the Python decoder makes of…, web_core_data(), default_setup_check() (+2 more)

### Community 42 - "setupCheck.test.ts"
Cohesion: 0.23
Nodes (10): defaultSetupCheck(), web_src_core_data_push_up, web_src_core_data_sit_up, ageGroup(), stationPoints(), Table, TABLES, fx (+2 more)

### Community 43 - "features.ts"
Cohesion: 0.29
Nodes (11): angle(), F, FEATURE_NAMES, frameFeatures(), JOINTS, nearSide(), norm(), Pt (+3 more)

### Community 44 - "load_yaml"
Cohesion: 0.35
Nodes (10): Task 3: Config models, M, load_yaml(), Path, ConfigError, A config file is missing, malformed, or has an invalid value., test_missing_file_is_config_error(), test_outside_needs_pair() (+2 more)

### Community 45 - "metrics.py"
Cohesion: 0.24
Nodes (10): bland_altman(), count_mae(), obo(), ndarray, Metrics in plain code (SPEC §9.1)., Average number of reps the count is off by., Off-by-one accuracy: share of clips counted within ±1 rep., (bias, lower limit, upper limit) of a − b; limits are bias ± 1.96 standard… (+2 more)

### Community 46 - "ThresholdPhaseModel"
Cohesion: 0.22
Nodes (7): ndarray, Phase of the last frame of `window` ([T, len(FEATURE_NAMES)])., Baseline phase model: depth of the driving joint plus the direction it is…, ThresholdPhaseModel, Synthetic Attempts labelled by the threshold baseline: enough to prove the…, synth_sequences(), test_baseline_phase_model_labels_are_learnable_targets()

### Community 47 - "AuthError"
Cohesion: 0.22
Nodes (8): Task 1: Repo skeleton and tooling, Exception, Claims of a valid ID token for this app client; AuthError otherwise., AuthError, IpptError, A request's token is missing, expired, or not for this app., Base class for all ippt errors., test_package_imports()

### Community 48 - "decode_yolo_pose"
Cohesion: 0.24
Nodes (8): decode_yolo_pose(), letterbox(), ndarray, BGR image [H, W, 3] → one Detection per person, in image pixels., Resize keeping aspect ratio and pad to size×size. Returns (image, scale,…, Decode YOLO26's NMS-free output [N, 6 + 17*3] = x1 y1 x2 y2 score class +…, test_decode_maps_boxes_and_keypoints_back_to_the_original_image(), test_letterbox_keeps_aspect_and_reports_scale_and_pad()

### Community 49 - "test_run_e1.py"
Cohesion: 0.25
Nodes (6): cv2, Extract frames from a video at a fixed rate (for teacher labelling and Label…, Experiment E1 (SPEC §9.4): does side-on or 45° diagonal give better scoring?, rows: {angle, count_abs_err, joint_conf} per clip. Winner: lowest count MAE,…, summarise_e1(), test_e1_picks_the_angle_with_lower_count_error()

### Community 50 - "pytest"
Cohesion: 0.25
Nodes (3): importlib_util, pytest, Parity fixtures: Python is the source of truth; the TypeScript port must…

### Community 51 - "IPPT Rep Scoring"
Cohesion: 0.25
Nodes (7): Deploy (AWS free tier), How it works, IPPT Rep Scoring, Licence, Run it, Status, VLM teacher (offline labelling)

### Community 52 - "AGENTS.md"
Cohesion: 0.29
Nodes (5): Commands, Gotchas, Read first, The seam that matters, Where code lives (`src/ippt/`)

### Community 53 - "test_synth.py"
Cohesion: 0.48
Nodes (6): Task 4: Synthetic motion generator, elbow_series(), test_clean_pushup_angles_reach_targets(), test_deterministic(), test_extra_person_adds_detection(), test_fault_P1_caps_lockout()

### Community 54 - "test_tracking.py"
Cohesion: 0.52
Nodes (6): Task 7: Subject Lock, _attempt(), test_ignores_walker(), test_lock_returns_false_without_people(), test_lost_then_recovered(), test_uses_track_ids()

### Community 55 - "12. MLOps"
Cohesion: 0.29
Nodes (7): 12. MLOps, CI/CD (GitHub Actions), Drift monitoring, Model stages in the registry, Retraining, The loop, Tools

### Community 56 - "15. Frameworks"
Cohesion: 0.29
Nodes (7): 15.1 At a glance, 15.2 Machine learning and computer vision, 15.3 Backend API and data, 15.4 Frontend, 15.5 MLOps, infrastructure and quality, 15.6 Testing the backend, 15. Frameworks

### Community 57 - "5. The scoring pipeline, stage by stage"
Cohesion: 0.29
Nodes (7): ① Setup Check — "Can we score from this camera?", ② Pose — "Where are the joints?", ③ Subject Lock — "Who is being scored?", ④ Rep Segmenter — "Where does each Rep start and end?", ⑤ Rep Judge — "Valid Rep or No-count, and why?", 5. The scoring pipeline, stage by stage, ⑥ Station Points — "What is it worth?"

### Community 59 - "schema.d.ts"
Cohesion: 0.33
Nodes (5): components, $defs, operations, paths, webhooks

### Community 60 - "CLAUDE.md"
Cohesion: 0.40
Nodes (3): Architecture (the parts spanning many files), Commands, Gotchas

### Community 61 - "11. Backend and AWS"
Cohesion: 0.40
Nodes (5): 11. Backend and AWS, Account and cost plan, Data model (Postgres, SQLAlchemy 2.x models, Alembic migrations), Services, Why Postgres, and why Neon (not Supabase)

### Community 62 - "8. Training"
Cohesion: 0.40
Nodes (5): 8.1 Pose fine-tune (stage ②), 8.2 Rep Segmenter (stage ④), 8.3 Learned judge (stage ⑤, v1.1), 8.4 Experiment hygiene, 8. Training

### Community 63 - "9. Evaluation and targets"
Cohesion: 0.40
Nodes (5): 9.1 Metrics in plain words, 9.2 v1 eval gate (a model ships only if all pass), 9.3 v1.1 agreement tests (against Raters), 9.4 Experiment E1 — camera angle, 9. Evaluation and targets

### Community 64 - "auth_error"
Cohesion: 0.50
Nodes (4): exception_handler, JSONResponse, Request, auth_error()

### Community 65 - "1. Problem and goals"
Cohesion: 0.50
Nodes (4): 1. Problem and goals, Goals, Non-goals, Problem

### Community 66 - "7. Data"
Cohesion: 0.50
Nodes (4): 7.1 Recommended datasets, 7.2 v1 data pipeline (public only), 7.3 v1.1 own data: Fault Recordings, 7. Data

### Community 67 - "test_phase_labels_follow_the_rep_shape"
Cohesion: 0.50
Nodes (4): phase_labels(), ndarray, Per-frame phase (top / going_down / bottom / going_up) from Rep spans and the…, test_phase_labels_follow_the_rep_shape()

### Community 68 - "run"
Cohesion: 0.67
Nodes (4): parametrize, run(), test_half_rep_is_still_a_span_without_bottom(), test_ten_clean_reps_give_ten_spans()

### Community 69 - "pose"
Cohesion: 0.50
Nodes (3): pose, url, version

### Community 70 - "10. Inference"
Cohesion: 0.67
Nodes (3): 10.1 Real-time, in the browser, 10.2 Server re-scoring (opt-in clips), 10. Inference

### Community 71 - "6. Scoring Rulebook"
Cohesion: 0.67
Nodes (3): 6. Scoring Rulebook, Push-up Station, Sit-up Station

### Community 72 - "per_reason_prf"
Cohesion: 0.67
Nodes (3): per_reason_prf(), Precision, recall and F1 for each No-count Reason code over a list of Reps., test_per_reason_prf()

### Community 73 - "teacher_label"
Cohesion: 0.67
Nodes (3): Path, Write one YOLO-pose .txt per image into `out`; returns how many people were…, teacher_label()

### Community 74 - "synth_reps"
Cohesion: 0.67
Nodes (3): ndarray, n synthetic Reps, each clean or with one fault, with multi-hot reason targets., synth_reps()

## Knowledge Gaps
- **154 isolated node(s):** `ippt`, `retrain.sh script`, `name`, `private`, `version` (+149 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 447 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `API (FastAPI)` connect `schemas.py` to `11. Backend and AWS`?**
  _High betweenness centrality (0.085) - this node is a cross-community bridge._
- **Why does `11. Backend and AWS` connect `11. Backend and AWS` to `schemas.py`, `IPPT Rep Scoring — Project Spec`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Why does `IPPT Rep Scoring — Project Spec` connect `IPPT Rep Scoring — Project Spec` to `1. Problem and goals`, `7. Data`, `10. Inference`, `6. Scoring Rulebook`, `SPEC.md`, `12. MLOps`, `15. Frameworks`, `5. The scoring pipeline, stage by stage`, `11. Backend and AWS`, `8. Training`, `9. Evaluation and targets`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Detection` (e.g. with `ConfidenceMeter` and `OnnxPose`) actually correct?**
  _`Detection` has 17 INFERRED edges - model-reasoned connections that need verification._
- **Are the 29 inferred relationships involving `RepSpec` (e.g. with `test_phase_labels_follow_the_rep_shape()` and `test_save_attempt_from_scorer_result_keeps_shadow_and_source()`) actually correct?**
  _`RepSpec` has 29 INFERRED edges - model-reasoned connections that need verification._
- **Are the 22 inferred relationships involving `Scorer` (e.g. with `The seam that matters` and `IPPT Rep Scoring Implementation Plan`) actually correct?**
  _`Scorer` has 22 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ippt`, `retrain.sh script`, `name` to the rest of the system?**
  _154 weakly-connected nodes found - possible documentation gaps or missing edges._