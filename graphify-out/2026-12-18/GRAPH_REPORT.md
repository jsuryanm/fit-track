# Graph Report - ippt-rep-scoring  (2026-12-18)

## Corpus Check
- 193 files · ~60,021 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .ini 1, .example 1)

## Summary
- 1189 nodes · 2624 edges · 124 communities (77 shown, 47 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 279 edges (avg confidence: 0.94)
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
- scorer.ts
- test_data_prep.py
- tcn.py
- package.json
- test_rescore.py
- RepSpec
- segmenter.ts
- scorer.test.ts
- test_models.py
- repcount.py
- frame_features
- SPEC.md
- .process
- keypoints.ts
- Review Focus
- Rulebook
- schemas.py
- json
- label_studio.py
- App
- Frame
- attempts.py
- PoseEstimator
- points.py
- Attempt.tsx
- ConfidenceMeter
- IPPT Rep Scoring — Project Spec
- ModelError
- me.py
- decode_yolo_pose
- compilerOptions
- synth_attempt
- judge_rep
- settings.json
- onnxPose.ts
- config.ts
- deps.py
- Detection
- points.ts
- features.ts
- load_yaml
- exceptions.py
- Scorer
- test_metrics_gate.py
- Course notebooks
- config.py
- pytest
- IPPT Rep Scoring
- count_mae
- Notebook template
- SubjectLock
- 12. MLOps
- 15. Frameworks
- 5. The scoring pipeline, stage by stage
- ndarray
- schema.d.ts
- CLAUDE.md
- 11. Backend and AWS
- 8. Training
- 9. Evaluation and targets
- test_synth.py
- 1. Problem and goals
- 7. Data
- test_phase_labels_follow_the_rep_shape
- Script-lesson template (for series taught as `.py` files, e.g. FastAPI)
- pose
- 10. Inference
- 6. Scoring Rulebook
- protect-files.sh
- post-edit.sh
- test_train_export.py
- LICENSES.md
- retrain.sh
- ippt
- api-and-db.md
- scoring-parity.md
- readme-template.md
- Language
- py_to_ipynb.py
- evaluate_pose_pck
- teacher_label
- GateResult
- id_switches
- GateTargets
- .lock
- synth_reps
- synth_sequences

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
- `Task 1: Repo skeleton and tooling` --references--> `train()`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → tests/train/test_train_export.py
- `Task 15: Database layer` --references--> `User`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/db/models.py
- `Task 16: FastAPI app` --references--> `User`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/db/models.py
- `Task 15: Database layer` --references--> `Attempt`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/db/models.py
- `Task 15: Database layer` --references--> `Rep`  [INFERRED]
  docs/superpowers/plans/2026-12-11-ippt-rep-scoring.md → src/ippt/db/models.py

## Import Cycles
- None detected.

## Communities (124 total, 47 thin omitted)

### Community 0 - "test_api.py"
Cohesion: 0.09
Nodes (27): cryptography_hazmat_primitives_asymmetric, fastapi_testclient, client(), session_dep(), user_dep(), engine(), FakeJwks, post() (+19 more)

### Community 1 - "main.py"
Cohesion: 0.10
Nodes (19): Task 1: Repo skeleton and tooling, Exception, exception_handler, fastapi, fastapi_responses, JSONResponse, mangum, Request (+11 more)

### Community 2 - "cli.py"
Cohesion: 0.08
Nodes (29): Task 13: Training and export, main(), Command line entry points used by the Makefile and dvc.yaml: `python -m…, JudgeConfig, JudgeNet, BaseModel, Path, Tensor (+21 more)

### Community 4 - "scorer.ts"
Cohesion: 0.15
Nodes (15): AttemptCreate, Screen, auth, Station, RepVerdict, AttemptResult, FrameUpdate, HALF_REP_REASON (+7 more)

### Community 5 - "test_data_prep.py"
Cohesion: 0.09
Nodes (26): random, scipy_io, convert_penn_action(), penn_label_to_yolo_lines(), penn_to_coco(), ndarray, Path, Penn Action → YOLO-pose. Penn has 13 joints; COCO has 17, so eyes and ears stay… (+18 more)

### Community 6 - "tcn.py"
Cohesion: 0.17
Nodes (16): loguru, os, pathlib, pydantic, Teacher pseudo-labels: a big pose model (yolo26x-pose) labels frames so the…, get_logger(), Loguru logging. Locally also writes timestamped files under logs/; on Lambda…, Path (+8 more)

### Community 7 - "package.json"
Cohesion: 0.06
Nodes (32): aws-amplify, onnxruntime-web, openapi-typescript, @types/node, @types/react, @types/react-dom, typescript, vite (+24 more)

### Community 8 - "test_rescore.py"
Cohesion: 0.13
Nodes (13): contextlib, parse_key(), UUID, `clips/<user_id>/<attempt_id>.webm` → (user_id, attempt_id); None for any other…, shutil, sqlalchemy, sqlalchemy_dialects_postgresql, sqlalchemy_orm (+5 more)

### Community 9 - "RepSpec"
Cohesion: 0.25
Nodes (17): RepSpec, codes(), make_scorer(), parametrize, run(), test_facing_left_and_walker_give_same_result(), test_half_rep_is_no_count_p2(), test_ignores_frames_after_time_up() (+9 more)

### Community 10 - "segmenter.ts"
Cohesion: 0.16
Nodes (8): Scorer, DRIVE, Mark, Phase, PhaseModel, RepSegmenter, RepSpan, settleEnd()

### Community 11 - "scorer.test.ts"
Cohesion: 0.18
Nodes (10): ref_node_fs, ref_node_path, vitest, web_src_core_data_scoring, dir, expectClose(), names, snake() (+2 more)

### Community 12 - "test_models.py"
Cohesion: 0.14
Nodes (31): alembic_autogenerate, alembic_config, alembic_migration, DeclarativeBase, create_attempt(), handler(), Attempt, Base (+23 more)

### Community 13 - "repcount.py"
Cohesion: 0.29
Nodes (7): csv, load_repcount(), Path, RepCount: per-video Rep spans (annotation.csv) and per-frame phase labels for…, Read annotation.csv: columns name, class, count, L1, L2, ...; L pairs are Rep…, RepCountClip, test_load_repcount_reads_rep_spans_and_filters_classes()

### Community 14 - "frame_features"
Cohesion: 0.10
Nodes (32): Task 2: Keypoints and features, angle(), frame_features(), near_side(), ndarray, Angle at b, in degrees, between b->a and b->c., The body side the camera sees best (higher mean confidence)., FEATURE_NAMES values for one person's [17, 3] keypoints. (+24 more)

### Community 15 - "SPEC.md"
Cohesion: 0.13
Nodes (10): Consequences, Considered Options, Real-time scoring runs on the user's device; AWS only runs always-free services, Considered Options, Fine-tune and ship Ultralytics YOLO26-pose, accepting AGPL-3.0, Considered Options, Rules judge No-count Reasons in production; a learned judge replaces them only after beating them in shadow mode, Consequences (+2 more)

### Community 17 - "keypoints.ts"
Cohesion: 0.15
Nodes (17): defaultSetupCheck(), SetupCheckConfig, area(), Detection, Frame, frameFromJson(), KP, BODY_PAIRS (+9 more)

### Community 18 - "Review Focus"
Cohesion: 0.14
Nodes (13): Global Constraints, IPPT Rep Scoring Implementation Plan, Review Focus, Task 10: Scorer (the deep module) and parity fixtures, Task 12: Data preparation, Task 17: Re-score Lambda, Task 18: Web core (TypeScript Scorer port), Task 19: Web app (+5 more)

### Community 19 - "Rulebook"
Cohesion: 0.22
Nodes (6): field_validator, model_validator, BaseModel, A Rep fails this rule when the feature measured `at` the given moment satisfies…, Rule, Rulebook

### Community 20 - "schemas.py"
Cohesion: 0.33
Nodes (15): Task 15: Database layer, API (FastAPI), AttemptDetail, AttemptOut, AttemptSummary, ClipRequest, Health, Page (+7 more)

### Community 21 - "json"
Cohesion: 0.10
Nodes (22): argparse, check(), Path, Check that course notebooks follow the house template. Exit 1 on any problem.…, json, re, main(), Compare reference metrics to recent production metrics: `python… (+14 more)

### Community 22 - "label_studio.py"
Cohesion: 0.20
Nodes (11): keypoints_from_export(), ndarray, Label Studio JSON: pre-annotate keypoints with teacher predictions, read…, Import tasks: one per image, pre-filled with the largest person's keypoints., Corrected keypoints per image as [17, 3] (x, y, 1 = labelled by a person, 0 =…, Rep labels per video from timeline ranges; label text is `valid` or…, rep_labels_from_export(), RepLabel (+3 more)

### Community 23 - "App"
Cohesion: 0.15
Nodes (12): react-dom, ref_schema, Api, createApi(), S, uploadClip(), attemptToCreate(), App() (+4 more)

### Community 24 - "Frame"
Cohesion: 0.24
Nodes (8): collections, SetupCheckConfig, Frame, ndarray, Stage ①: can we score from this camera? (SPEC §5 ①) Five checks run on the pose…, Shoulder-midpoint → hip-midpoint vector in pixels., SetupChecker, SetupStatus

### Community 25 - "attempts.py"
Cohesion: 0.36
Nodes (9): base64, _decode(), _encode(), list_attempts(), datetime, get, Session, UUID (+1 more)

### Community 26 - "PoseEstimator"
Cohesion: 0.16
Nodes (12): Commands, Gotchas, Read first, The seam that matters, Task 11: Pose adapters and video scoring, evaluate_counts(), Path, Count MAE, OBO and seconds to re-score a 60 s clip (scaled from the slowest… (+4 more)

### Community 27 - "points.py"
Cohesion: 0.18
Nodes (15): importlib, age_group(), load_table(), PointsResult, Stage ⑦: convert Valid Reps to Station Points using the IPPT table for the…, Index of the age group (0 = up to 21 ... last = 60 and above) in the tables., station_points(), End the Attempt. A Rep still in progress at time-up is not counted. (+7 more)

### Community 28 - "Attempt.tsx"
Cohesion: 0.21
Nodes (10): react, pick(), CameraPose, loopFrames(), defaultRulebook(), defaultScoring(), SetupStatus, AttemptPage() (+2 more)

### Community 29 - "ConfidenceMeter"
Cohesion: 0.33
Nodes (3): ConfidenceMeter, ndarray, Wraps a PoseEstimator and records the Subject's mean keypoint confidence per…

### Community 30 - "IPPT Rep Scoring — Project Spec"
Cohesion: 0.14
Nodes (14): 13. Privacy and security, 14. Repository layout, 16. Milestones, 17. Risks and honest limits, 18. Future: agentic coach, 19. How this maps to CV engineer job descriptions, 20. Decision log, 2. Scope: v1 and v1.1 (+6 more)

### Community 31 - "ModelError"
Cohesion: 0.26
Nodes (9): main(), make_pose(), ModelError, A model file can't be loaded or returns output of the wrong shape., _arr(), OnnxPose, Path, UltralyticsPose (+1 more)

### Community 32 - "me.py"
Cohesion: 0.13
Nodes (18): datetime, delete, Task 16: FastAPI app, HTTPAuthorizationCredentials, put, current_user(), get_s3(), get_session() (+10 more)

### Community 33 - "decode_yolo_pose"
Cohesion: 0.24
Nodes (8): decode_yolo_pose(), letterbox(), ndarray, BGR image [H, W, 3] → one Detection per person, in image pixels., Resize keeping aspect ratio and pad to size×size. Returns (image, scale,…, Decode YOLO26's NMS-free output [N, 6 + 17*3] = x1 y1 x2 y2 score class +…, test_decode_maps_boxes_and_keypoints_back_to_the_original_image(), test_letterbox_keeps_aspect_and_reports_scale_and_pad()

### Community 34 - "compilerOptions"
Cohesion: 0.14
Nodes (13): compilerOptions, esModuleInterop, jsx, lib, module, moduleResolution, noUncheckedIndexedAccess, resolveJsonModule (+5 more)

### Community 35 - "synth_attempt"
Cohesion: 0.27
Nodes (15): copy, _drive_range(), Frames for an Attempt: hold the start position, do each Rep, hold again., synth_attempt(), parametrize, _run(), test_cropped_feet_gives_whole_body_message(), test_front_on_camera_gives_angle_message() (+7 more)

### Community 36 - "judge_rep"
Cohesion: 0.09
Nodes (25): InferenceSession, judge_rep(), _measure(), ndarray, Judge one Rep from its per-frame features ([T, len(FEATURE_NAMES)]). Frames…, RepVerdict, OnnxLearnedJudge, OnnxPhaseModel (+17 more)

### Community 37 - "settings.json"
Cohesion: 0.25
Nodes (7): hooks, PostToolUse, PreToolUse, permissions, allow, deny, $schema

### Community 38 - "onnxPose.ts"
Cohesion: 0.32
Nodes (3): SIZES, decodeYoloPose(), OnnxPose

### Community 39 - "config.ts"
Cohesion: 0.18
Nodes (14): Rule, Rulebook, ruleFails(), ScoringConfig, web_src_core_data_rulebook, web_src_core_data_setup_check, argmax(), argmin() (+6 more)

### Community 40 - "deps.py"
Cohesion: 0.09
Nodes (26): alembic, BaseSettings, Engine, fastapi_security, functools, jwt, run(), pydantic_settings (+18 more)

### Community 41 - "Detection"
Cohesion: 0.16
Nodes (7): Detection, One person in one frame. Coordinates are pixels or normalised; only ratios are…, ReplayPose, ReplayPose, A fake PoseEstimator: ignores the image and replays synth detections, one frame…, ReplayPose, test_score_video_missing_file_raises_data_error()

### Community 42 - "points.ts"
Cohesion: 0.33
Nodes (6): web_src_core_data_push_up, web_src_core_data_sit_up, ageGroup(), stationPoints(), Table, TABLES

### Community 43 - "features.ts"
Cohesion: 0.33
Nodes (10): angle(), F, FEATURE_NAMES, frameFeatures(), JOINTS, nearSide(), norm(), Pt (+2 more)

### Community 44 - "load_yaml"
Cohesion: 0.30
Nodes (11): Task 3: Config models, M, load_yaml(), Path, ConfigError, A config file is missing, malformed, or has an invalid value., test_gate_yaml_matches_spec_defaults(), test_missing_file_is_config_error() (+3 more)

### Community 45 - "exceptions.py"
Cohesion: 0.28
Nodes (7): extract_frames(), Path, Extract frames from a video at a fixed rate (for teacher labelling and Label…, DataError, Every error this package raises on purpose is an IpptError., A dataset file is missing or doesn't match the expected format., test_extract_frames_samples_at_requested_rate()

### Community 46 - "Scorer"
Cohesion: 0.11
Nodes (31): build(), main(), onnx_pose_fixture(), Config and points tables for the TypeScript port, as JSON (one source of truth:…, A hand-built YOLO26-pose output [1, 6, 57] and what the Python decoder makes of…, web_core_data(), build_runtime(), scorer() (+23 more)

### Community 47 - "test_metrics_gate.py"
Cohesion: 0.18
Nodes (12): check_gate(), row(), GateRow, main(), per_reason_prf(), Precision, recall and F1 for each No-count Reason code over a list of Reps., parametrize, test_gate_fails_on_each_target_individually() (+4 more)

### Community 48 - "Course notebooks"
Cohesion: 0.25
Nodes (7): Common mistakes, Course notebooks, Database lessons (sqlalchemy series, FastAPI DB lessons), Generic examples, not this repo's domain, Per-series notes, Size and scope, Workflow

### Community 49 - "config.py"
Cohesion: 0.11
Nodes (28): collections_abc, cv2, dataclasses, numpy, Write Python→TypeScript parity fixtures: synthetic Attempt frames plus the…, Re-score Lambda: an opt-in clip lands in S3 → score it on the server → store it…, Typed configs loaded from configs/*.yaml. A bad file fails at load time, naming…, Experiment E1 (SPEC §9.4): does side-on or 45° diagonal give better scoring? (+20 more)

### Community 50 - "pytest"
Cohesion: 0.13
Nodes (12): importlib_util, pytest, Feed the next frame's phase. Returns a RepSpan when a Rep has just finished., RepSegmenter, RepSpan, Parity fixtures: Python is the source of truth; the TypeScript port must…, parametrize, run() (+4 more)

### Community 51 - "IPPT Rep Scoring"
Cohesion: 0.29
Nodes (6): Deploy (AWS free tier), How it works, IPPT Rep Scoring, Licence, Run it, Status

### Community 52 - "count_mae"
Cohesion: 0.18
Nodes (12): bland_altman(), count_mae(), obo(), pck(), ndarray, Average number of reps the count is off by., Off-by-one accuracy: share of clips counted within ±1 rep., (bias, lower limit, upper limit) of a − b; limits are bias ± 1.96 standard… (+4 more)

### Community 53 - "Notebook template"
Cohesion: 0.33
Nodes (5): Cell sequence (in this order), Code voice, Complete example (stdlib `json`, so it doesn't overlap any real series), Markdown voice, Notebook template

### Community 54 - "SubjectLock"
Cohesion: 0.21
Nodes (11): Task 7: Subject Lock, _iou(), ndarray, Stage ③: keep following the same person (the Subject) while others walk through…, The Subject's Detection in this frame, or None while they are out of view., SubjectLock, _attempt(), test_ignores_walker() (+3 more)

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

### Community 64 - "test_synth.py"
Cohesion: 0.39
Nodes (7): Task 4: Synthetic motion generator, elbow_series(), test_clean_pushup_angles_reach_targets(), test_deterministic(), test_extra_person_adds_detection(), test_fault_P1_caps_lockout(), test_frame_timing()

### Community 65 - "1. Problem and goals"
Cohesion: 0.50
Nodes (4): 1. Problem and goals, Goals, Non-goals, Problem

### Community 66 - "7. Data"
Cohesion: 0.50
Nodes (4): 7.1 Recommended datasets, 7.2 v1 data pipeline (public only), 7.3 v1.1 own data: Fault Recordings, 7. Data

### Community 67 - "test_phase_labels_follow_the_rep_shape"
Cohesion: 0.50
Nodes (4): phase_labels(), ndarray, Per-frame phase (top / going_down / bottom / going_up) from Rep spans and the…, test_phase_labels_follow_the_rep_shape()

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

### Community 74 - "test_train_export.py"
Cohesion: 0.19
Nodes (12): Module, onnxruntime, ONNX Runtime wrappers for the learned models. No torch import: these run in the…, export_onnx(), Path, Tensor, Export to ONNX with a dynamic batch axis (and a dynamic time axis for per-frame…, losses() (+4 more)

### Community 114 - "Language"
Cohesion: 0.29
Nodes (6): Before the attempt, IPPT Rep Scoring, Labelled data, Language, Relationships, The test

### Community 115 - "py_to_ipynb.py"
Cohesion: 0.47
Nodes (5): convert(), flush(), Convert a percent-format .py source into an output-free nbformat-4 notebook.…, _source(), _strip_md()

### Community 116 - "evaluate_pose_pck"
Cohesion: 0.40
Nodes (6): evaluate_pose_pck(), load_yolo_pose_samples(), ndarray, (image, ground-truth keypoints [17, 3] in pixels) for each labelled image of a…, PCK@thr in percent; the largest detection is the Subject, a miss scores 0 for…, test_pose_pck_with_labels_on_disk()

### Community 117 - "teacher_label"
Cohesion: 0.40
Nodes (5): Path, Write one YOLO-pose .txt per image into `out`; returns how many people were…, teacher_label(), _det(), test_teacher_label_writes_yolo_lines_for_confident_people()

### Community 119 - "id_switches"
Cohesion: 0.50
Nodes (4): id_switches(), Frames where Subject Lock follows someone other than the true Subject (losing…, test_id_switches_counts_frames_where_the_lock_follows_someone_else(), test_id_switches_zero_with_a_walker_crossing()

### Community 120 - "GateTargets"
Cohesion: 0.67
Nodes (3): Task 14: Evaluation and eval gate, GateTargets, BaseModel

### Community 122 - "synth_reps"
Cohesion: 0.67
Nodes (3): ndarray, n synthetic Reps, each clean or with one fault, with multi-hot reason targets., synth_reps()

## Knowledge Gaps
- **176 isolated node(s):** `post-edit.sh script`, `$schema`, `allow`, `deny`, `PreToolUse` (+171 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 478 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **47 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `IPPT Rep Scoring — Project Spec` connect `IPPT Rep Scoring — Project Spec` to `1. Problem and goals`, `7. Data`, `10. Inference`, `6. Scoring Rulebook`, `SPEC.md`, `12. MLOps`, `15. Frameworks`, `5. The scoring pipeline, stage by stage`, `11. Backend and AWS`, `8. Training`, `9. Evaluation and targets`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Why does `API (FastAPI)` connect `schemas.py` to `11. Backend and AWS`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Why does `11. Backend and AWS` connect `11. Backend and AWS` to `schemas.py`, `IPPT Rep Scoring — Project Spec`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `Detection` (e.g. with `ConfidenceMeter` and `tasks_with_predictions()`) actually correct?**
  _`Detection` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Are the 28 inferred relationships involving `RepSpec` (e.g. with `test_phase_labels_follow_the_rep_shape()` and `test_save_attempt_from_scorer_result_keeps_shadow_and_source()`) actually correct?**
  _`RepSpec` has 28 INFERRED edges - model-reasoned connections that need verification._
- **Are the 21 inferred relationships involving `Scorer` (e.g. with `The seam that matters` and `IPPT Rep Scoring Implementation Plan`) actually correct?**
  _`Scorer` has 21 INFERRED edges - model-reasoned connections that need verification._
- **What connects `post-edit.sh script`, `$schema`, `allow` to the rest of the system?**
  _176 weakly-connected nodes found - possible documentation gaps or missing edges._