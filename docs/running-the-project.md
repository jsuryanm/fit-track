# Running the project

Step-by-step instructions: from a fresh machine to tests, training, models and AWS. Each section says what you
need, what to type, and how to know it worked.

If you only want to **run the tests**, read sections 1–3. If you want to **train models**, add sections 5–7.
AWS deployment is not on this branch: see this file on the `deployment` branch.

> **Not an official IPPT tool.** The points tables are unverified (see `README.md`).

---

## 0. What you can do on which machine

| Goal | Needs | Time |
|------|-------|------|
| Run tests and the web app | Any laptop with Docker | 15 min |
| Score a video on your machine | The above + a `pose.onnx` model | +10 min |
| Fine-tune the pose model | NVIDIA GPU (the project was built on an RTX 4060, 8 GB) + datasets | hours |

No GPU and no datasets are needed for the tests: they use synthetic data (`src/ippt/data/synth.py`).

---

## 1. Install the tools

| Tool | Version | Used for | Check |
|------|---------|----------|-------|
| Python | 3.12+ | Everything in `src/` and `services/` | `python3 --version` |
| [uv](https://docs.astral.sh/uv/) | recent | Python environments and commands | `uv --version` |
| Node.js | 22 | The web app | `node --version` |
| Docker | recent | Local PostgreSQL | `docker --version` |
| Git | any | Source control | `git --version` |

On **WSL**, keep the repository inside the Linux file system (`/home/<you>/…`), not under `/mnt/c`. If Docker pulls fail
with `docker-credential-desktop.exe: exec format error`, run Docker commands with `DOCKER_CONFIG` pointing at a
temporary folder that contains a file `config.json` holding `{}`.

---

## 2. Get the code and install dependencies

```bash
git clone <repository-url> ippt-rep-scoring
cd ippt-rep-scoring

# Python: core + API + serving extras (enough for tests, the API and video scoring)
uv sync --extra serve --extra api

# Web app
cd web && npm ci && cd ..
```

Optional Python extras:

| Extra | Adds | When you need it |
|-------|------|------------------|
| `serve` | `onnxruntime`, OpenCV | Scoring videos |
| `api` | FastAPI, SQLAlchemy, Alembic, psycopg, boto3 | API, database, migrations |
| `train` | PyTorch, Ultralytics, MLflow, DVC, Evidently | Training, evaluation, `dvc` commands |

`make` targets that need an extra (training, DVC) add it for you with `uv run --extra train …`.

---

## 3. Start the database and run the tests

Tests use a **real PostgreSQL** (SQLite is not supported anywhere in this project).

```bash
make db-up        # postgres:17 in Docker, port 5432, user/password "ippt", database "ippt_test"
make test         # pytest  (hides the GPU: the tests are CPU-only)
make lint         # ruff + mypy
make web-test     # vitest
make web-build    # type-check and build the web app
```

**Success looks like:** all four commands finish with exit code 0. `make test` prints about 160 passed (a few torch
tests are skipped if `torch` is not installed).

Useful variants:

```bash
uv run pytest tests/test_scoring.py -q          # one file
uv run pytest -k "points" -q                    # tests matching a word
IPPT_TEST_DATABASE_URL=postgresql://user:pw@host:5432/db uv run pytest   # another Postgres
make db-down                                    # stop the database container
```

If a test says `run make db-up`, the database is not reachable on port 5432.

---

## 4. Configuration and environment variables

### 4.1 Python services (`IPPT_` prefix, from the environment or a `.env` file in the repo root)

| Variable | Meaning | Example / default |
|----------|---------|-------------------|
| `IPPT_DATABASE_URL` | Postgres URL (required by API, rescore and Alembic) | `postgresql://ippt:ippt@localhost:5432/ippt_test` |
| `IPPT_COGNITO_REGION` | Region of the Cognito user pool | `ap-southeast-1` |
| `IPPT_COGNITO_USER_POOL_ID` | Cognito user pool ID | from stack output `UserPoolId` |
| `IPPT_COGNITO_CLIENT_ID` | Cognito app client ID | from stack output `UserPoolClientId` |
| `IPPT_CLIPS_BUCKET` | S3 bucket for Attempt Clips | `ippt-rep-scoring-clips-<account>` |
| `IPPT_MODELS_DIR` | Folder with `pose.onnx` etc. (re-score) | `models` |
| `IPPT_TEST_DATABASE_URL` | Test database (tests only) | defaults to the `make db-up` database |

The database URL must be **Postgres**. Anything else raises `ConfigError`. Plain `postgresql://` is accepted and
switched to the psycopg 3 driver for you. **Never commit a `.env` file** or paste a real URL into a document.

### 4.2 Web app (`web/.env.local`, read by Vite at build time)

| Variable | Meaning |
|----------|---------|
| `VITE_COGNITO_USER_POOL_ID` | Same as `IPPT_COGNITO_USER_POOL_ID` |
| `VITE_COGNITO_CLIENT_ID` | Same as `IPPT_COGNITO_CLIENT_ID` |

### 4.3 Tuning the scoring (no environment variables)

All scoring numbers live in `configs/`: see [`code-guide.md`](./code-guide.md) (section 4).
After editing them: `make fixtures`, then `make test web-test`.

---

## 5. Datasets

Raw data is **never committed**: `data/raw/` is git-ignored and DVC tracks only prepared outputs.
Read the licence of every dataset before training a model you publish (`data/LICENSES.md`).

| Dataset | Used for | Where to put it | Notes |
|---------|----------|-----------------|-------|
| [Penn Action](https://dreamdragon.github.io/PennAction) | Pose fine-tuning (push-ups, sit-ups) | `data/raw/Penn_Action/` | Human-labelled 13-joint skeletons, mapped to the 17 COCO keypoints |
| [RepCount](https://github.com/SvipRepetitionCounting/TransRAC) | Rep Segmenter training and count evaluation | `data/raw/RepCount/` with `annotation.csv` and `videos/` | Gives start and end frames of every Rep |
| [COCO-Pose](https://cocodataset.org/#keypoints-2017) | Forgetting guard (COCO mAP must not drop more than 2) | Ultralytics can download it | Used by the eval gate |
| Multi-View Fitness (Mendeley Data) | Experiment E1: side-on vs 45° camera | `data/raw/` | Optional |
| PushupBench | Held-out evaluation | `data/raw/` | Optional |
| Your own **Fault Recordings** | Learned judge (v1.1) | `data/raw/` | Needs written consent from every Subject and two Raters (SPEC §7.3) |

### 5.1 Prepare Penn Action

```bash
make data
# = uv run --extra train dvc repro prepare_penn
# = python -m ippt.cli prepare-penn --root data/raw/Penn_Action --out data/yolo/penn_action
```

**Success looks like:** `data/yolo/penn_action/` exists with images, labels and a `data.yaml`. DVC records the result
in `dvc.lock`.

### 5.2 The rules that keep results honest

1. **Split by video, never by frame.** Frames of one video never appear in both train and test (`data/splits.py`).
2. **Test labels are human-checked** and the **test set is frozen**: it never changes once created.
3. Everything is versioned with DVC.

### 5.3 What is not automated yet

- The Rep Segmenter data is built by `prepare_repcount_push_up` and `prepare_repcount_sit_up` (`ippt.cli prepare-repcount`):
  it runs `models/pose.onnx` over every RepCount clip of the Station, sampled at 15 fps, and saves the features and
  phase labels as `data/processed/repcount_<station>.npz`. So it needs `models/pose.onnx` first (section 6).
- `train-judge` trains on **synthetic** Reps (`data: null` in `configs/judge/gru.yaml`) until Fault Recordings are labelled.
  That is a smoke test, not a real model.
- Label Studio helpers and the teacher labeller exist in `src/ippt/labeling/`, but there is no pipeline stage that
  calls them.

---

## 6. Models

### 6.1 What the project uses

| Model | File | Required? | Trained by |
|-------|------|-----------|------------|
| Pose (YOLO26n-pose) | `models/pose.onnx` | **Yes**, for video scoring, re-score and the web app | `train_pose`, `export` |
| Rep Segmenter (TCN) | `models/tcn_<station>.onnx` | No: falls back to the threshold phase model | `train_segmenter` |
| Learned judge (GRU) | `models/judge.onnx` | No: no shadow verdicts without it | `train_judge` |
| Version record | `models/versions.json` | No | `versions` stage (`make versions`): a content hash per model file |

`models/` is git-ignored. Weights are produced by training or fetched with `dvc pull`.
Ultralytics YOLO26 is **AGPL-3.0**, which is why this repository is AGPL-3.0 (ADR 0002).

### 6.2 Quickest path: an untuned pose model (no GPU, no datasets)

Good enough to try the pipeline end to end, not good enough to trust the scores:

```bash
mkdir -p models
uv run --extra train yolo export model=yolo26n-pose.pt format=onnx imgsz=640 simplify=True
mv yolo26n-pose.onnx models/pose.onnx
make rescore-local VIDEO=/path/to/clip.mp4 STATION=push_up
```

(`yolo26n-pose.pt` downloads automatically the first time.) The last command prints an `AttemptResult` as JSON.
Add `--age 25` through `uv run python -m ippt.cli score-video … --age 25` to get Station Points.

### 6.3 Full path: fine-tune and export (needs a GPU)

```bash
make data          # 1. prepare Penn Action (section 5.1)
make train         # 2. dvc repro train_pose train_segmenter train_segmenter_sit_up
make eval          # 3. metrics on the frozen test sets + the eval gate
make export        # 4. models/pose.onnx from runs/pose/yolo26n/weights/best.pt
```

What each step runs (`dvc.yaml`):

| Stage | Command | Output |
|-------|---------|--------|
| `prepare_penn` | `ippt.cli prepare-penn` | `data/yolo/penn_action/` |
| `train_pose` | `ippt.cli train-pose --config configs/pose/yolo26n.yaml` | `runs/pose/yolo26n/` |
| `prepare_repcount_push_up`, `prepare_repcount_sit_up` | `ippt.cli prepare-repcount` (needs `models/pose.onnx`) | `data/processed/repcount_<station>.npz` |
| `train_segmenter`, `train_segmenter_sit_up` | `train-tcn`, `export tcn`, copy | `models/segmenter/<station>/`, `models/tcn_<station>.onnx` |
| `train_judge` | `train-judge`, `export judge`, copy | `models/judge/`, `models/judge.onnx` |
| `evaluate` | `python -m ippt.eval.run …` | `metrics/candidate.json` |
| `export` | `yolo export … format=onnx` | `models/pose.onnx` |
| `versions` | `ippt.cli write-versions` | `models/versions.json` |

Training settings are in `configs/pose/yolo26n.yaml` (100 epochs, image size 640, batch 16), `configs/segmenter/tcn.yaml`
and `configs/judge/gru.yaml`. Runs are logged to MLflow. Run `dvc repro` on a single stage with
`uv run --extra train dvc repro <stage>`.

### 6.4 The eval gate: when a model may ship

`make eval` ends with `python -m ippt.eval.gate metrics/candidate.json`. Every row of `configs/gate.yaml` must pass:

| Row | Limit |
|-----|-------|
| `min_pck_gain` | PCK@0.1 at least 5 points better than the off-the-shelf model |
| `max_coco_drop` | COCO pose mAP may drop by at most 2 points |
| `max_count_mae` | Rep count error at most 1.0 |
| `min_obo` | At least 85% of clips counted within ±1 Rep |
| `max_id_switches` | 0 Subject ID switches |
| `min_browser_fps`, `max_rescore_ratio` | Speed limits |

A failed gate means: do not ship that model.

### 6.5 Make the model reachable

| Consumer | How it gets `pose.onnx` |
|----------|--------------------------|
| Local video scoring | `models/pose.onnx` (default of `--pose`) |
| Web app (local) | Copy the file to `web/public/models/pose.onnx`. `manifest.json` points the browser at `/models/pose.onnx` |
| Web app (AWS) | Upload to the models bucket; see section 8.6 |

### 6.6 Retraining later

```bash
make retrain      # dvc repro train_pose train_segmenter train_segmenter_sit_up evaluate, then the eval gate (GPU)
```

Retraining is manual, after a drift alarm or monthly. Opt-in clips are **not** pulled into training yet (clips are
uploaded with `consent_rescore`; training would need `consent_training` and a labelling stage).

---

## 7. Run the app on your machine

Three terminals.

**1. Database and migrations**

```bash
make db-up
export IPPT_DATABASE_URL=postgresql://ippt:ippt@localhost:5432/ippt_test
uv run --extra api alembic upgrade head        # creates the four tables
```

**2. API** (needs Cognito values for real sign-in; see section 4)

```bash
export IPPT_COGNITO_USER_POOL_ID=… IPPT_COGNITO_CLIENT_ID=…
uv run --extra api --with uvicorn uvicorn services.api.main:app --port 8000
```

Open <http://localhost:8000/docs> for the interactive API page. `/health` needs no sign-in.

**3. Web app**

```bash
cd web
# web/.env.local: VITE_COGNITO_USER_POOL_ID=…  VITE_COGNITO_CLIENT_ID=…
npm run dev
```

Vite proxies `/api/*` to `localhost:8000`. The camera needs HTTPS or `localhost`, and `public/models/pose.onnx` must
exist (section 6.5).

Regenerate the API types after changing request or response models: `make openapi`.

---

## 8. Important commands

### `make` targets

| Command | What it does |
|---------|--------------|
| `make db-up` / `make db-down` | Start / stop the local Postgres |
| `make test` | Python tests (CPU only) |
| `make lint` | `ruff check` + `mypy src` |
| `make web-test` / `make web-build` | Web tests / production build |
| `make fixtures` | Regenerate parity fixtures and web data files after a scoring or config change |
| `make openapi` | Export the API schema and regenerate the web API types |
| `make data` | Prepare Penn Action (`dvc repro prepare_penn`) |
| `make train` | Pose fine-tune + Rep Segmenter (GPU) |
| `make eval` | Metrics and the eval gate |
| `make export` | Export `models/pose.onnx` |
| `make retrain` | Retrain, evaluate, gate |
| `make versions` | Write `models/versions.json` |
| `make rescore-local VIDEO=… STATION=push_up` | Score a local video |
| `make notebooks` | Check and run all teaching notebooks (slow; needs the notebook database) |

### Other commands

| Command | What it does |
|---------|--------------|
| `uv run python -m ippt.cli score-video clip.mp4 --station sit_up --age 25` | Score a video, print JSON |
| `uv run python -m ippt.eval.gate metrics/candidate.json` | Run the eval gate |
| `uv run --extra train dvc repro <stage>` / `dvc dag` / `dvc status` | DVC pipeline |
| `uv run --extra train dvc pull` | Fetch tracked data and models from the DVC remote |
| `uv run --extra api alembic upgrade head` | Apply migrations |
| `uv run --extra api alembic revision --autogenerate -m "…"` | Draft a migration (then read and fix it) |
| `uv run --extra api alembic check` | Fail if models and migrations disagree |
| `uv run --extra api alembic current --check-heads` | Fail if the database is not at the newest revision |
| `uv run python scripts/drift_report.py ref.json cur.json` | Compare reference and recent metrics; exit 1 on drift |
| `cd web && npm run dev` | Web dev server |

---

## 9. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `run make db-up` in a test error | Postgres not on port 5432 | `make db-up`; stop other Postgres servers using 5432 |
| `ConfigError: IPPT_DATABASE_URL must be a Postgres URL` | Empty or non-Postgres URL | Set `IPPT_DATABASE_URL=postgresql://…` |
| Python crashes (segfault) when importing torch | WSL2 and a CUDA wheel | Prefix commands with `CUDA_VISIBLE_DEVICES=` (`make test` already does) |
| `docker-credential-desktop.exe: exec format error` | WSL credential helper | Use a temporary `DOCKER_CONFIG` (section 1) |
| `FileNotFoundError: models/pose.onnx` | No model | Section 6.2 or 6.3 |
| `test_web_core_data_files_are_current` fails | A config or points file changed | `make fixtures` |
| CI "OpenAPI drift" fails | API models changed | `make openapi`, commit `web/src/api/` |
| Web app shows no camera view or model error | `public/models/pose.onnx` missing | Section 6.5 |
| `dvc repro` stops on a missing file | Raw datasets absent | Section 5 |
| Files named `*:Zone.Identifier` appear | Windows downloads under WSL | Delete them; never commit them |

---

## 10. Known gaps (as of this writing)

Honest list of things that are not done or not proven, so nobody is surprised:

- **No real training run has been verified here.** Tests cover the training code on synthetic data only.
- **The new RepCount and `versions` stages have only run on synthetic data in tests**, never on the real dataset.
- **The learned judge** trains on synthetic Reps until Fault Recordings are labelled by two Raters.
- **Cognito sign-in and S3 clip upload** have never run against real AWS. Nothing re-scores uploaded clips on this branch.
- Points tables are for male servicemen only and are marked unverified.

See also: [`code-guide.md`](./code-guide.md), [`SPEC.md`](../SPEC.md), [`GLOSSARY.md`](../GLOSSARY.md), [`docs/adr/`](./adr/).
