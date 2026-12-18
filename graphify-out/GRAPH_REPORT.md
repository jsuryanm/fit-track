# Graph Report - ippt-rep-scoring  (2026-12-18)

## Corpus Check
- 209 files · ~80,343 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 32 file(s) not represented in the graph (top: .ipynb 17, (none) 9, .ini 1)

## Summary
- 1681 nodes · 3261 edges · 137 communities (95 shown, 42 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 285 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `359bc822`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_api.py
- main.py
- cli.py
- subprocess
- App.tsx
- test_data_prep.py
- numpy
- package.json
- models.py
- synth_attempt
- Scorer
- config.ts
- test_models.py
- repcount.py
- frame_features
- SPEC.md
- Scorer
- keypoints.ts
- Review Focus
- 02_path_and_query_parameters.py
- schemas.py
- monitoring.py
- label_studio.py
- 📚 Lesson Highlights
- Detection
- User
- PoseEstimator
- points.py
- Attempt.tsx
- ConfidenceMeter
- IPPT Rep Scoring — Project Spec
- UltralyticsPose
- 01_introduction_and_fundamentals.py
- decode_yolo_pose
- compilerOptions
- test_setup_check.py
- test_train_export.py
- settings.json
- onnxPose.ts
- scorer.ts
- deps.py
- test_video.py
- points.ts
- features.ts
- config.py
- exceptions.py
- ThresholdPhaseModel
- test_metrics_gate.py
- Course notebooks
- scoring.py
- pytest
- IPPT Rep Scoring
- run.py
- Notebook template
- SubjectLock
- 12. MLOps
- 15. Frameworks
- 5. The scoring pipeline, stage by stage
- 📚 Notebook Highlights
- schema.d.ts
- CLAUDE.md
- 11. Backend and AWS
- 8. Training
- 9. Evaluation and targets
- 04_response_models_and_status_codes.py
- 1. Problem and goals
- 7. Data
- 📚 Notebook Highlights
- Script-lesson template (for series taught as `.py` files, e.g. FastAPI)
- pose
- 10. Inference
- 6. Scoring Rulebook
- protect-files.sh
- post-edit.sh
- 📚 Notebook Highlights
- LICENSES.md
- retrain.sh
- ippt
- api-and-db.md
- scoring-parity.md
- readme-template.md
- Language
- json
- 03_request_bodies_and_pydantic_models.py
- 📚 Notebook Highlights
- 📚 Notebook Highlights
- test_run_e1.py
- 📚 Notebook Highlights
- 📚 Notebook Highlights
- test_rescore.py
- synth.py
- features.py
- 📚 Notebook Highlights
- 📚 boto3 Notebooks - Complete boto3 Course
- 📚 Notebook Highlights
- courses/README.md
- 📚 SQLAlchemy Notebooks - Complete SQLAlchemy Course
- Common Issues & Solutions
- Common Issues & Solutions
- test_segmenter.py
- 🚀 Quick Start
- 🚀 Quick Start
- Table
- per_reason_prf

## God Nodes (most connected - your core abstractions)
1. `synth_attempt()` - 54 edges
2. `Detection` - 37 edges
3. `RepSpec` - 34 edges
4. `Scorer` - 33 edges
5. `Frame` - 27 edges
6. `IPPT Rep Scoring — Project Spec` - 24 edges
7. `frame_features()` - 22 edges
8. `Review Focus` - 22 edges
9. `User` - 21 edges
10. `ThresholdPhaseModel` - 20 edges

## Surprising Connections (you probably didn't know these)
- `Task 15: Database layer` --references--> `User`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/db/models.py
- `Task 15: Database layer` --references--> `Attempt`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/db/models.py
- `Task 15: Database layer` --references--> `Rep`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/db/models.py
- `Task 15: Database layer` --references--> `Clip`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/db/models.py
- `Task 15: Database layer` --references--> `session_scope()`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/db/session.py

## Import Cycles
- None detected.

## Communities (137 total, 42 thin omitted)

### Community 0 - "test_api.py"
Cohesion: 0.10
Nodes (26): cryptography_hazmat_primitives_asymmetric, client(), session_dep(), user_dep(), engine(), FakeJwks, post(), fixture (+18 more)

### Community 1 - "main.py"
Cohesion: 0.13
Nodes (13): exception_handler, fastapi, fastapi_responses, JSONResponse, mangum, Request, auth_error(), FastAPI app. On Lambda: `handler = Mangum(app)` behind an API Gateway HTTP API… (+5 more)

### Community 2 - "cli.py"
Cohesion: 0.09
Nodes (27): main(), Command line entry points used by the Makefile and dvc.yaml: `python -m…, JudgeConfig, JudgeNet, BaseModel, Path, Tensor, [B, 64, F] resampled Rep features → [B, n_reasons] logits (multi-label). (+19 more)

### Community 4 - "App.tsx"
Cohesion: 0.09
Nodes (24): aws-amplify, react-dom, ref_schema, Api, createApi(), S, uploadClip(), AttemptCreate (+16 more)

### Community 5 - "test_data_prep.py"
Cohesion: 0.09
Nodes (27): collections, random, scipy_io, convert_penn_action(), penn_label_to_yolo_lines(), penn_to_coco(), ndarray, Path (+19 more)

### Community 6 - "numpy"
Cohesion: 0.12
Nodes (23): cv2, loguru, numpy, os, pathlib, pydantic, Re-score Lambda: an opt-in clip lands in S3 → score it on the server → store it…, Teacher pseudo-labels: a big pose model (yolo26x-pose) labels frames so the… (+15 more)

### Community 7 - "package.json"
Cohesion: 0.06
Nodes (31): onnxruntime-web, openapi-typescript, @types/node, @types/react, @types/react-dom, typescript, vite, @vitejs/plugin-react (+23 more)

### Community 8 - "models.py"
Cohesion: 0.20
Nodes (8): alembic, run(), sqlalchemy, sqlalchemy_dialects_postgresql, sqlalchemy_orm, _now(), datetime, Postgres tables (SPEC §11). JSON is JSONB on Postgres and plain JSON on SQLite,…

### Community 9 - "synth_attempt"
Cohesion: 0.16
Nodes (30): Task 4: Synthetic motion generator, Frames for an Attempt: hold the start position, do each Rep, hold again., RepSpec, synth_attempt(), Synthetic Attempts labelled by the threshold baseline: enough to prove the…, synth_sequences(), test_phase_labels_follow_the_rep_shape(), AlwaysNoCount (+22 more)

### Community 10 - "Scorer"
Cohesion: 0.36
Nodes (4): Scorer, RepSpan, settleEnd(), AttemptPage()

### Community 11 - "config.ts"
Cohesion: 0.13
Nodes (18): ref_node_fs, ref_node_path, vitest, defaultRulebook(), defaultScoring(), Rule, web_src_core_data_rulebook, web_src_core_data_scoring (+10 more)

### Community 12 - "test_models.py"
Cohesion: 0.20
Nodes (19): alembic_autogenerate, alembic_config, alembic_migration, Rep, datetime, Session, Save an Attempt. One function for the live API and the re-score Lambda, so both…, Store an Attempt and its Reps. Counts come from the Reps, and Station Points… (+11 more)

### Community 13 - "repcount.py"
Cohesion: 0.20
Nodes (10): csv, load_repcount(), phase_labels(), ndarray, Path, RepCount: per-video Rep spans (annotation.csv) and per-frame phase labels for…, Read annotation.csv: columns name, class, count, L1, L2, ...; L pairs are Rep…, Per-frame phase (top / going_down / bottom / going_up) from Rep spans and the… (+2 more)

### Community 14 - "frame_features"
Cohesion: 0.21
Nodes (17): Task 2: Keypoints and features, angle(), frame_features(), near_side(), ndarray, Angle at b, in degrees, between b->a and b->c., The body side the camera sees best (higher mean confidence)., FEATURE_NAMES values for one person's [17, 3] keypoints. (+9 more)

### Community 15 - "SPEC.md"
Cohesion: 0.13
Nodes (10): Consequences, Considered Options, Real-time scoring runs on the user's device; AWS only runs always-free services, Considered Options, Fine-tune and ship Ultralytics YOLO26-pose, accepting AGPL-3.0, Considered Options, Rules judge No-count Reasons in production; a learned judge replaces them only after beating them in shadow mode, Consequences (+2 more)

### Community 16 - "Scorer"
Cohesion: 0.19
Nodes (7): LearnedJudge, Protocol, RepVerdict, FrameUpdate, End the Attempt. A Rep still in progress at time-up is not counted., RepResult, Scorer

### Community 17 - "keypoints.ts"
Cohesion: 0.17
Nodes (14): SetupCheckConfig, area(), Detection, Frame, frameFromJson(), KP, BODY_PAIRS, Check (+6 more)

### Community 18 - "Review Focus"
Cohesion: 0.12
Nodes (14): Global Constraints, IPPT Rep Scoring Implementation Plan, Review Focus, Task 10: Scorer (the deep module) and parity fixtures, Task 12: Data preparation, Task 17: Re-score Lambda, Task 18: Web core (TypeScript Scorer port), Task 19: Web app (+6 more)

### Community 19 - "02_path_and_query_parameters.py"
Cohesion: 0.10
Nodes (36): alias, Notebook 04: Pagination & Waiters, catalogue(), Category, demo_enum_and_order(), demo_list_query(), demo_path_parameters(), demo_query_models() (+28 more)

### Community 20 - "schemas.py"
Cohesion: 0.31
Nodes (15): Task 15: Database layer, API (FastAPI), AttemptDetail, AttemptOut, AttemptSummary, ClipRequest, Health, Page (+7 more)

### Community 21 - "monitoring.py"
Cohesion: 0.18
Nodes (12): main(), Compare reference metrics to recent production metrics: `python…, drift_report(), emf_line(), psi(), ndarray, Production monitoring: CloudWatch metric lines and a small drift report. Drift…, One CloudWatch Embedded Metric Format JSON line (CloudWatch turns it into… (+4 more)

### Community 22 - "label_studio.py"
Cohesion: 0.19
Nodes (13): keypoints_from_export(), ndarray, Label Studio JSON: pre-annotate keypoints with teacher predictions, read…, Import tasks: one per image, pre-filled with the largest person's keypoints., Corrected keypoints per image as [17, 3] (x, y, 1 = labelled by a person, 0 =…, Rep labels per video from timeline ranges; label text is `valid` or…, rep_labels_from_export(), RepLabel (+5 more)

### Community 23 - "📚 Lesson Highlights"
Cohesion: 0.06
Nodes (35): 11 Progressive Lessons, 1. Install Dependencies, 1. "Module not found" errors, 2. Run Lesson 01, 2. `RuntimeError: The starlette.testclient module requires the httpx package`, 3. Lesson 09: `⚠️ Set DATABASE_URL in courses/.env` or "connection refused", 3. Start PostgreSQL before Lesson 09, 4. A route returns the wrong handler (e.g. `/users/me` hits `/users/{user_id}`) (+27 more)

### Community 24 - "Detection"
Cohesion: 0.15
Nodes (11): Detection, Frame, Per-frame pose data: COCO-17 keypoint indices, a Detection, and a Frame., One person in one frame. Coordinates are pixels or normalised; only ratios are…, ndarray, Stage ①: can we score from this camera? (SPEC §5 ①) Five checks run on the pose…, Shoulder-midpoint → hip-midpoint vector in pixels., SetupChecker (+3 more)

### Community 25 - "User"
Cohesion: 0.14
Nodes (22): base64, Task 16: FastAPI app, HTTPAuthorizationCredentials, current_user(), The signed-in User; created on their first request., create_attempt(), _decode(), _encode() (+14 more)

### Community 26 - "PoseEstimator"
Cohesion: 0.20
Nodes (9): Commands, Gotchas, Read first, The seam that matters, Task 11: Pose adapters and video scoring, PoseEstimator, Protocol, Path (+1 more)

### Community 27 - "points.py"
Cohesion: 0.21
Nodes (14): importlib, age_group(), load_table(), PointsResult, Stage ⑦: convert Valid Reps to Station Points using the IPPT table for the…, Index of the age group (0 = up to 21 ... last = 60 and above) in the tables., station_points(), parametrize (+6 more)

### Community 28 - "Attempt.tsx"
Cohesion: 0.21
Nodes (10): react, pick(), CameraPose, loopFrames(), defaultSetupCheck(), SetupStatus, run(), SetupPage() (+2 more)

### Community 29 - "ConfidenceMeter"
Cohesion: 0.33
Nodes (3): ConfidenceMeter, ndarray, Wraps a PoseEstimator and records the Subject's mean keypoint confidence per…

### Community 30 - "IPPT Rep Scoring — Project Spec"
Cohesion: 0.14
Nodes (14): 13. Privacy and security, 14. Repository layout, 16. Milestones, 17. Risks and honest limits, 18. Future: agentic coach, 19. How this maps to CV engineer job descriptions, 20. Decision log, 2. Scope: v1 and v1.1 (+6 more)

### Community 31 - "UltralyticsPose"
Cohesion: 0.22
Nodes (9): main(), make_pose(), Path, Write one YOLO-pose .txt per image into `out`; returns how many people were…, teacher_label(), OnnxPose, Path, UltralyticsPose (+1 more)

### Community 32 - "01_introduction_and_fundamentals.py"
Cohesion: 0.13
Nodes (28): asyncio, count_books(), create_book(), delete_book(), demo_docs(), demo_first_route(), demo_http_methods(), demo_return_values() (+20 more)

### Community 33 - "decode_yolo_pose"
Cohesion: 0.22
Nodes (9): _arr(), decode_yolo_pose(), letterbox(), ndarray, BGR image [H, W, 3] → one Detection per person, in image pixels., Resize keeping aspect ratio and pad to size×size. Returns (image, scale,…, Decode YOLO26's NMS-free output [N, 6 + 17*3] = x1 y1 x2 y2 score class +…, test_decode_maps_boxes_and_keypoints_back_to_the_original_image() (+1 more)

### Community 34 - "compilerOptions"
Cohesion: 0.14
Nodes (13): compilerOptions, esModuleInterop, jsx, lib, module, moduleResolution, noUncheckedIndexedAccess, resolveJsonModule (+5 more)

### Community 35 - "test_setup_check.py"
Cohesion: 0.27
Nodes (12): copy, parametrize, _run(), test_cropped_feet_gives_whole_body_message(), test_front_on_camera_gives_angle_message(), test_good_start_pose_passes_after_hold(), test_no_one_in_frame_gives_one_person_message(), test_not_passed_before_hold() (+4 more)

### Community 36 - "test_train_export.py"
Cohesion: 0.09
Nodes (29): Task 13: Training and export, InferenceSession, Module, onnxruntime, build_runtime(), scorer(), (s3 client, pose factory, scorer factory(station), model_versions) from the…, OnnxLearnedJudge (+21 more)

### Community 37 - "settings.json"
Cohesion: 0.25
Nodes (7): hooks, PostToolUse, PreToolUse, permissions, allow, deny, $schema

### Community 38 - "onnxPose.ts"
Cohesion: 0.32
Nodes (3): SIZES, decodeYoloPose(), OnnxPose

### Community 39 - "scorer.ts"
Cohesion: 0.14
Nodes (16): ruleFails(), ScoringConfig, Station, argmax(), argmin(), DRIVE, judgeRep(), LearnedJudge (+8 more)

### Community 40 - "deps.py"
Cohesion: 0.10
Nodes (27): BaseSettings, collections_abc, fastapi_security, functools, jwt, pydantic_settings, Verify Cognito ID tokens (RS256, checked against the user pool's published…, Verifier (+19 more)

### Community 41 - "test_video.py"
Cohesion: 0.27
Nodes (8): blank_video(), factory(), parametrize, A fake PoseEstimator: ignores the image and replays synth detections, one frame…, ReplayPose, test_score_video_counts_reps_from_replayed_poses(), test_score_video_missing_file_raises_data_error(), types

### Community 42 - "points.ts"
Cohesion: 0.40
Nodes (5): web_src_core_data_push_up, web_src_core_data_sit_up, ageGroup(), stationPoints(), TABLES

### Community 43 - "features.ts"
Cohesion: 0.33
Nodes (10): angle(), F, FEATURE_NAMES, frameFeatures(), JOINTS, nearSide(), norm(), Pt (+2 more)

### Community 44 - "config.py"
Cohesion: 0.14
Nodes (20): Task 3: Config models, M, default_setup_check(), load_yaml(), BaseModel, field_validator, model_validator, Path (+12 more)

### Community 45 - "exceptions.py"
Cohesion: 0.16
Nodes (16): Task 1: Repo skeleton and tooling, Exception, extract_frames(), Path, Extract frames from a video at a fixed rate (for teacher labelling and Label…, AuthError, DataError, IpptError (+8 more)

### Community 46 - "ThresholdPhaseModel"
Cohesion: 0.17
Nodes (18): build(), main(), onnx_pose_fixture(), Write Python→TypeScript parity fixtures: synthetic Attempt frames plus the…, Config and points tables for the TypeScript port, as JSON (one source of truth:…, A hand-built YOLO26-pose output [1, 6, 57] and what the Python decoder makes of…, web_core_data(), default_rulebook() (+10 more)

### Community 47 - "test_metrics_gate.py"
Cohesion: 0.15
Nodes (16): argparse, Task 14: Evaluation and eval gate, check_gate(), row(), GateResult, GateRow, GateTargets, main() (+8 more)

### Community 48 - "Course notebooks"
Cohesion: 0.25
Nodes (7): Common mistakes, Course notebooks, Database lessons (sqlalchemy series, FastAPI DB lessons), Generic examples, not this repo's domain, Per-series notes, Size and scope, Workflow

### Community 49 - "scoring.py"
Cohesion: 0.15
Nodes (12): dataclasses, The Scorer: the one deep module. Frames in, Valid Reps and Station Points out.…, PhaseModel, ndarray, Protocol, Stage ④: find where each Rep starts and ends. A PhaseModel labels the latest…, Frame index where the Rep really ends: the Subject's return to the start…, Phase of the last frame of `window` ([T, len(FEATURE_NAMES)]). (+4 more)

### Community 50 - "pytest"
Cohesion: 0.25
Nodes (3): importlib_util, pytest, Parity fixtures: Python is the source of truth; the TypeScript port must…

### Community 51 - "IPPT Rep Scoring"
Cohesion: 0.29
Nodes (6): Deploy (AWS free tier), How it works, IPPT Rep Scoring, Licence, Run it, Status

### Community 52 - "run.py"
Cohesion: 0.12
Nodes (24): bland_altman(), count_mae(), obo(), pck(), ndarray, Metrics in plain code (SPEC §9.1)., Average number of reps the count is off by., Off-by-one accuracy: share of clips counted within ±1 rep. (+16 more)

### Community 53 - "Notebook template"
Cohesion: 0.33
Nodes (5): Cell sequence (in this order), Code voice, Complete example (stdlib `json`, so it doesn't overlap any real series), Markdown voice, Notebook template

### Community 54 - "SubjectLock"
Cohesion: 0.18
Nodes (11): Task 7: Subject Lock, _iou(), ndarray, Pick the largest, most central person as the Subject., The Subject's Detection in this frame, or None while they are out of view., SubjectLock, _attempt(), test_ignores_walker() (+3 more)

### Community 55 - "12. MLOps"
Cohesion: 0.29
Nodes (7): 12. MLOps, CI/CD (GitHub Actions), Drift monitoring, Model stages in the registry, Retraining, The loop, Tools

### Community 56 - "15. Frameworks"
Cohesion: 0.29
Nodes (7): 15.1 At a glance, 15.2 Machine learning and computer vision, 15.3 Backend API and data, 15.4 Frontend, 15.5 MLOps, infrastructure and quality, 15.6 Testing the backend, 15. Frameworks

### Community 57 - "5. The scoring pipeline, stage by stage"
Cohesion: 0.29
Nodes (7): ① Setup Check — "Can we score from this camera?", ② Pose — "Where are the joints?", ③ Subject Lock — "Who is being scored?", ④ Rep Segmenter — "Where does each Rep start and end?", ⑤ Rep Judge — "Valid Rep or No-count, and why?", 5. The scoring pipeline, stage by stage, ⑥ Station Points — "What is it worth?"

### Community 58 - "📚 Notebook Highlights"
Cohesion: 0.06
Nodes (35): 12 Progressive Notebooks, 1. Install Dependencies, 1. "Module not found" errors, 2. `RuntimeError: mat1 and mat2 shapes cannot be multiplied`, 2. Start Jupyter, 3. Begin with Notebook 01, 3. Loss does not go down, 4. `torch.load` fails with "Weights only load failed" (+27 more)

### Community 59 - "schema.d.ts"
Cohesion: 0.33
Nodes (5): components, $defs, operations, paths, webhooks

### Community 60 - "CLAUDE.md"
Cohesion: 0.25
Nodes (5): Claude Code specifics, Don't, Known issues, Workflow, Claims of a valid ID token for this app client; AuthError otherwise.

### Community 61 - "11. Backend and AWS"
Cohesion: 0.40
Nodes (5): 11. Backend and AWS, Account and cost plan, Data model (Postgres, SQLAlchemy 2.x models, Alembic migrations), Services, Why Postgres, and why Neon (not Supabase)

### Community 62 - "8. Training"
Cohesion: 0.40
Nodes (5): 8.1 Pose fine-tune (stage ②), 8.2 Rep Segmenter (stage ④), 8.3 Learned judge (stage ⑤, v1.1), 8.4 Experiment hygiene, 8. Training

### Community 63 - "9. Evaluation and targets"
Cohesion: 0.40
Nodes (5): 9.1 Metrics in plain words, 9.2 v1 eval gate (a model ships only if all pass), 9.3 v1.1 agreement tests (against Raters), 9.4 Experiment E1 — camera angle, 9. Evaluation and targets

### Community 64 - "04_response_models_and_status_codes.py"
Cohesion: 0.11
Nodes (34): add_to_cart(), Book, create_cart(), create_user(), delete_cart(), demo_direct_response(), demo_documented_responses(), demo_input_vs_output() (+26 more)

### Community 65 - "1. Problem and goals"
Cohesion: 0.50
Nodes (4): 1. Problem and goals, Goals, Non-goals, Problem

### Community 66 - "7. Data"
Cohesion: 0.50
Nodes (4): 7.1 Recommended datasets, 7.2 v1 data pipeline (public only), 7.3 v1.1 own data: Fault Recordings, 7. Data

### Community 67 - "📚 Notebook Highlights"
Cohesion: 0.06
Nodes (35): 10 Progressive Notebooks, 1. Install Dependencies, 1. "Module not found" errors, 2. Start Jupyter, 2. "The filesystem tracking backend ... is in maintenance mode", 3. Begin with Notebook 01, 3. The MLflow UI shows no runs, 4. Look at your runs in the MLflow UI (optional) (+27 more)

### Community 68 - "Script-lesson template (for series taught as `.py` files, e.g. FastAPI)"
Cohesion: 0.50
Nodes (3): Layout (in this order), Rules, Script-lesson template (for series taught as `.py` files, e.g. FastAPI)

### Community 69 - "pose"
Cohesion: 0.50
Nodes (3): pose, url, version

### Community 70 - "10. Inference"
Cohesion: 0.67
Nodes (3): 10.1 Real-time, in the browser, 10.2 Server re-scoring (opt-in clips), 10. Inference

### Community 71 - "6. Scoring Rulebook"
Cohesion: 0.67
Nodes (3): 6. Scoring Rulebook, Push-up Station, Sit-up Station

### Community 74 - "📚 Notebook Highlights"
Cohesion: 0.06
Nodes (34): 11 Progressive Notebooks, 1. Install Dependencies, 1. "Module not found" errors, 2. Colors look wrong (blue and red swapped), 2. Start Jupyter, 3. Begin with Notebook 01, 3. `cv2.imshow` crashes or does nothing, 4. `cv2.imread` returns `None` (+26 more)

### Community 114 - "Language"
Cohesion: 0.29
Nodes (6): Before the attempt, IPPT Rep Scoring, Labelled data, Language, Relationships, The test

### Community 115 - "json"
Cohesion: 0.14
Nodes (16): hits(), output_text(), Path, Fail if executed notebooks printed deprecation warnings. Exit 1 on any hit. Run…, check(), Path, Check that course notebooks follow the house template. Exit 1 on any problem.…, convert() (+8 more)

### Community 116 - "03_request_bodies_and_pydantic_models.py"
Cohesion: 0.11
Nodes (31): Body, add_to_wishlist(), Book, create_book(), create_item(), create_order(), Customer, demo_body_path_query() (+23 more)

### Community 117 - "📚 Notebook Highlights"
Cohesion: 0.06
Nodes (33): 10 Progressive Notebooks, 1. Install Dependencies, 1. "Module not found" errors, 2. `dvc: command not found` inside the notebook, 2. Start Jupyter, 3. Begin with Notebook 01, 3. `git commit` fails with "Please tell me who you are", 4. `ERROR: failed to push data to the cloud` with an S3 remote (+25 more)

### Community 118 - "📚 Notebook Highlights"
Cohesion: 0.06
Nodes (33): 10 Progressive Notebooks, 1. Install Dependencies, 1. "Module not found" errors, 2. `ImportError: cannot import name 'infer_dtype_from_object'`, 2. Start Jupyter, 3. Begin with Notebook 01, 3. Code from old tutorials fails (`ColumnMapping`, `TestSuite`, `evidently.metric_preset`), 4. `ValueError: No regression 'default' in data definition` (+25 more)

### Community 119 - "test_run_e1.py"
Cohesion: 0.17
Nodes (11): Experiment E1 (SPEC §9.4): does side-on or 45° diagonal give better scoring?, rows: {angle, count_abs_err, joint_conf} per clip. Winner: lowest count MAE,…, summarise_e1(), id_switches(), Frames where Subject Lock follows someone other than the true Subject (losing…, ReplayPose, test_e1_picks_the_angle_with_lower_count_error(), test_evaluate_counts_reports_mae_obo_and_time() (+3 more)

### Community 120 - "📚 Notebook Highlights"
Cohesion: 0.06
Nodes (33): 10 Progressive Notebooks, 1. Install Dependencies, 1. "Module not found" errors, 2. `ModuleNotFoundError: No module named 'onnxscript'` from `torch.onnx.export`, 2. Start Jupyter, 3. Begin with Notebook 01, 3. `DeprecationWarning: You are using the legacy TorchScript-based ONNX export`, 4. `INVALID_ARGUMENT : Got invalid dimensions for input` (+25 more)

### Community 121 - "📚 Notebook Highlights"
Cohesion: 0.06
Nodes (33): 10 Progressive Notebooks, 1. Install Dependencies, 1. "Module not found" errors, 2. `AttributeError: 'X' object has no attribute 'dict'` or `@validator` deprecation warnings, 2. Start Jupyter, 3. Begin with Notebook 01, 3. `ImportError: BaseSettings has been moved to the pydantic-settings package`, 4. Validator raised `TypeError` and it crashed instead of producing a `ValidationError` (+25 more)

### Community 122 - "test_rescore.py"
Cohesion: 0.12
Nodes (21): contextlib, DeclarativeBase, Engine, handler(), parse_key(), UUID, `clips/<user_id>/<attempt_id>.webm` → (user_id, attempt_id); None for any other…, shutil (+13 more)

### Community 123 - "synth.py"
Cohesion: 0.18
Nodes (17): KP, COCO-17 keypoint indices., _box(), _circle_intersections(), _drive_range(), _keypoints(), _mirror(), _pushup_pose() (+9 more)

### Community 124 - "features.py"
Cohesion: 0.23
Nodes (14): Per-frame features from one person's keypoints, measured on the side nearer the…, judge_rep(), _measure(), ndarray, Stage ⑤: decide whether one Rep is a Valid Rep, a No-count (with reasons), or…, Judge one Rep from its per-frame features ([T, len(FEATURE_NAMES)]). Frames…, parametrize, rep_feats() (+6 more)

### Community 125 - "📚 Notebook Highlights"
Cohesion: 0.17
Nodes (11): Notebook 01: Introduction & Fundamentals, Notebook 03: ORM Declarative Models, Notebook 04: Sessions & Unit of Work, Notebook 06: Relationships & Loading, Notebook 07: Postgres Types & Upsert, Notebook 08: Transactions & Concurrency, Notebook 09: Migrations with Alembic, Notebook 10: End-to-End Project (+3 more)

### Community 126 - "📚 boto3 Notebooks - Complete boto3 Course"
Cohesion: 0.20
Nodes (10): 10 Progressive Notebooks, 📚 Additional Resources, 📚 boto3 Notebooks - Complete boto3 Course, 📖 Course Structure, For Beginners (New to boto3), For Intermediate Students (Have boto3 experience), 🎓 Learning Path, 📁 Project Structure (+2 more)

### Community 127 - "📚 Notebook Highlights"
Cohesion: 0.20
Nodes (9): Notebook 01: Introduction & Fundamentals, Notebook 02: S3 Objects, Notebook 03: S3 Presigned URLs, Notebook 05: Error Handling & Retries, Notebook 07: SQS & SNS Messaging, Notebook 08: Testing with Stubber, Notebook 09: Lambda & Mangum Project, Notebook 10: Production & Best Practices (+1 more)

### Community 128 - "courses/README.md"
Cohesion: 0.22
Nodes (5): ✅ Checking the courses, 🗂️ Courses, 🐘 Database lessons (SQLAlchemy, FastAPI lesson on databases), 📚 Framework Courses, 🚀 Quick Start

### Community 129 - "📚 SQLAlchemy Notebooks - Complete SQLAlchemy Course"
Cohesion: 0.22
Nodes (9): 11 Progressive Notebooks, 📚 Additional Resources, 📖 Course Structure, For Beginners (New to SQLAlchemy), For Intermediate Students (Have SQLAlchemy experience), 🎓 Learning Path, 📁 Project Structure, 📚 SQLAlchemy Notebooks - Complete SQLAlchemy Course (+1 more)

### Community 130 - "Common Issues & Solutions"
Cohesion: 0.29
Nodes (7): 1. "Module not found" errors, 2. `UnStubbedResponseError: Unexpected API Call`, 3. A waiter never succeeds against a stub, 4. `RuntimeError: This event loop is already running` when calling a Mangum handler, 5. `NoCredentialsError` or `NoRegionError`, Common Issues & Solutions, 🐛 Troubleshooting

### Community 131 - "Common Issues & Solutions"
Cohesion: 0.29
Nodes (7): 1. "Module not found" errors, 2. `RuntimeError: ⚠️ Set DATABASE_URL in courses/.env`, 3. `connection refused` on port 5433, 4. `NoSuchModuleError: Can't load plugin: sqlalchemy.dialects:postgres`, 5. A notebook stopped half-way and left tables behind, Common Issues & Solutions, 🐛 Troubleshooting

### Community 132 - "test_segmenter.py"
Cohesion: 0.43
Nodes (6): parametrize, run(), test_half_rep_is_still_a_span_without_bottom(), test_ten_clean_reps_give_ten_spans(), test_two_frame_flicker_adds_no_rep(), test_unfinished_rep_is_not_emitted()

### Community 133 - "🚀 Quick Start"
Cohesion: 0.33
Nodes (6): 1. Install Dependencies, 2. Start PostgreSQL and set `DATABASE_URL`, 3. Start Jupyter, 4. Begin with Notebook 01, Prerequisites, 🚀 Quick Start

### Community 134 - "🚀 Quick Start"
Cohesion: 0.40
Nodes (5): 1. Install Dependencies, 2. Start Jupyter, 3. Begin with Notebook 01, Prerequisites, 🚀 Quick Start

### Community 135 - "Table"
Cohesion: 0.50
Nodes (4): Notebook 06: DynamoDB Basics, Notebook 02: Core Tables & Expressions, 🎯 What You'll Learn, Table

### Community 136 - "per_reason_prf"
Cohesion: 0.67
Nodes (3): per_reason_prf(), Precision, recall and F1 for each No-count Reason code over a list of Reps., test_per_reason_prf()

## Knowledge Gaps
- **437 isolated node(s):** `post-edit.sh script`, `$schema`, `allow`, `deny`, `PreToolUse` (+432 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 768 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **42 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `📚 Notebook Highlights` connect `📚 Notebook Highlights` to `02_path_and_query_parameters.py`, `📚 boto3 Notebooks - Complete boto3 Course`, `Table`?**
  _High betweenness centrality (0.345) - this node is a cross-community bridge._
- **Why does `Notebook 09: Lambda & Mangum Project` connect `📚 Notebook Highlights` to `test_rescore.py`?**
  _High betweenness centrality (0.262) - this node is a cross-community bridge._
- **Why does `event()` connect `test_rescore.py` to `📚 Notebook Highlights`?**
  _High betweenness centrality (0.261) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `Detection` (e.g. with `ConfidenceMeter` and `tasks_with_predictions()`) actually correct?**
  _`Detection` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Are the 28 inferred relationships involving `RepSpec` (e.g. with `test_phase_labels_follow_the_rep_shape()` and `test_save_attempt_from_scorer_result_keeps_shadow_and_source()`) actually correct?**
  _`RepSpec` has 28 INFERRED edges - model-reasoned connections that need verification._
- **Are the 21 inferred relationships involving `Scorer` (e.g. with `The seam that matters` and `IPPT Rep Scoring Implementation Plan`) actually correct?**
  _`Scorer` has 21 INFERRED edges - model-reasoned connections that need verification._
- **What connects `post-edit.sh script`, `$schema`, `allow` to the rest of the system?**
  _437 weakly-connected nodes found - possible documentation gaps or missing edges._