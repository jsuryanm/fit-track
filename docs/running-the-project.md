# Running the project

Step-by-step instructions: from a fresh machine to tests, training, models and AWS. Each section says what you
need, what to type, and how to know it worked.

If you only want to **run the tests**, read sections 1–3. If you want to **train models**, add sections 5–7. If you
want to **deploy**, add section 8.

> **Not an official IPPT tool.** The points tables are unverified (see `README.md`).

---

## 0. What you can do on which machine

| Goal | Needs | Time |
|------|-------|------|
| Run tests and the web app | Any laptop with Docker | 15 min |
| Score a video on your machine | The above + a `pose.onnx` model | +10 min |
| Fine-tune the pose model | NVIDIA GPU (the project was built on an RTX 4060, 8 GB) + datasets | hours |
| Deploy to AWS | AWS account, Neon Postgres, Docker, AWS SAM CLI | 1–2 hours |

No GPU and no datasets are needed for the tests: they use synthetic data (`src/ippt/data/synth.py`).

---

## 1. Install the tools

| Tool | Version | Used for | Check |
|------|---------|----------|-------|
| Python | 3.12+ | Everything in `src/` and `services/` | `python3 --version` |
| [uv](https://docs.astral.sh/uv/) | recent | Python environments and commands | `uv --version` |
| Node.js | 22 | The web app | `node --version` |
| Docker | recent | Local PostgreSQL, Lambda images | `docker --version` |
| Git | any | Source control | `git --version` |
| AWS CLI + [SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html) | recent | Deploy only | `sam --version` |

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
| `serve` | `onnxruntime`, OpenCV | Scoring videos, re-score Lambda |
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
| `IPPT_DATABASE_URL_PARAM` | Name of an SSM SecureString holding the URL. Wins over `IPPT_DATABASE_URL` (used on Lambda) | `/ippt/database_url` |
| `IPPT_COGNITO_REGION` | Region of the Cognito user pool | `ap-southeast-1` |
| `IPPT_COGNITO_USER_POOL_ID` | Cognito user pool ID | from stack output `UserPoolId` |
| `IPPT_COGNITO_CLIENT_ID` | Cognito app client ID | from stack output `UserPoolClientId` |
| `IPPT_CLIPS_BUCKET` | S3 bucket for Attempt Clips | `ippt-rep-scoring-clips-<account>` |
| `IPPT_MODELS_BUCKET` | S3 bucket for models | from stack output `ModelsBucketName` |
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
uv run --extra train yolo export model=yolo26n-pose.pt format=onnx imgsz=640 simplify=True nms=False
mv yolo26n-pose.onnx models/pose.onnx
make rescore-local VIDEO=/path/to/clip.mp4 STATION=push_up
```

(`nms=False` keeps YOLO26's NMS-free output; without it the decoder fails with `cannot reshape array`.)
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
| Re-score Lambda | The Docker image copies `./models` (`services/rescore/Dockerfile`), so fill `models/` **before** `docker build` |
| Web app (AWS) | Upload to the models bucket; see section 8.6 |

### 6.6 Retraining later

```bash
make retrain      # dvc repro train_pose train_segmenter train_segmenter_sit_up evaluate, then the eval gate (GPU)
```

Retraining is manual, after a drift alarm or monthly. Opt-in clips are **not** pulled into training yet (clips are
uploaded with `consent_rescore`; training would need `consent_training` and a labelling stage).

### 6.7 Compare RTMPose with YOLO (ADR 0005)

Fetch the published RTMPose-s and RTMDet-nano (person) weights once. YOLO's `models/pose.onnx` comes from 6.2 or 6.3:

```bash
base=https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk
tmp=$(mktemp -d)
curl -fL -o "$tmp/pose.zip" $base/rtmpose-s_simcc-body7_pt-body7_420e-256x192-acd4a1ef_20230504.zip
curl -fL -o "$tmp/det.zip" $base/rtmdet_nano_8xb32-100e_coco-obj365-person-05d8511e.zip
unzip -p "$tmp/pose.zip" '*/end2end.onnx' > models/rtmpose_s.onnx
unzip -p "$tmp/det.zip" '*/end2end.onnx' > models/rtmdet_nano_person.onnx
```

List your clips in a CSV. `reps` is every Rep, Valid Reps and No-counts together; `valid_reps` is optional.
Count only the first 60 s of a clip: the Scorer ignores later frames (`attempt_s`).

```csv
video,station,reps,valid_reps
clip01.mp4,push_up,12,9
```

```bash
uv run --extra serve python -m ippt.eval.compare --clips clips.csv --out metrics/compare.json
```

Add `--yolo-data data/yolo/penn_action` for PCK@0.1. Models and their `min_conf` are in `configs/compare.yaml`.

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

## 8. AWS setup and deployment

> **Deploys change real cloud resources and can cost money.** Read this section fully first. The commands marked
> 🚨 create or change resources: run them yourself, on purpose. Tools working in this repository (including Claude
> Code) are told never to run `make deploy`, `sam deploy`, `aws s3 rm|sync` or `git push --force` without an explicit ask.

### 8.1 What gets created (`infra/template.yaml`, one SAM stack: `ippt-rep-scoring`)

| Resource | Purpose |
|----------|---------|
| S3 `WebBucket` + CloudFront | Hosts the web app over HTTPS; routes `/api/*` to the API and `/models/*` to the models bucket |
| S3 `ModelsBucket` | The production `pose.onnx` the browser downloads |
| S3 `ClipsBucket` | Opt-in Attempt Clips. **Deleted after 30 days.** Upload triggers the re-score Lambda (prefix `clips/`) |
| Cognito user pool + client | Sign-in by email and password (min. 10 characters) |
| HTTP API + `ApiFunction` | FastAPI on Lambda (container image) |
| `RescoreFunction` | Container Lambda: 3008 MB, 300 s, 2 GB temp storage |
| SNS topic + 3 CloudWatch alarms | Scoring gap, keypoint confidence, API errors |
| AWS Budget | Emails you at 80% of a **$1** monthly budget |

Region: `ap-southeast-1` (Singapore). No VPC, no NAT gateway, no EC2.

### 8.2 One-time account preparation

1. **AWS account.** Create an IAM user or role for yourself and run `aws configure` (or SSO). New accounts start on the
   **Free plan**: it ends after 6 months or when credits run out, and the account closes unless you upgrade. **Move to
   the Paid plan before month 6** to keep the demo live. Expected cost at demo traffic: about $0–1/month.
2. **Neon Postgres.** Create a project in the AWS Singapore region. Copy the **pooled** connection string (it uses
   PgBouncer; Lambda opens many short connections).
3. **Store the URL in SSM** (a SecureString, so it is encrypted and never in a template or repo):

   ```bash
   aws ssm put-parameter --name /ippt/database_url --type SecureString \
     --value 'postgresql://USER:PASSWORD@HOST/DB?sslmode=require' --region ap-southeast-1
   ```

   Type the value yourself; do not share it or put it in a file under git.
4. **Create the container repositories** (two private ECR repositories, for example `ippt-api` and `ippt-rescore`).

### 8.3 Build and push the two images

```bash
# from the repo root
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
REGISTRY=$ACCOUNT.dkr.ecr.ap-southeast-1.amazonaws.com
aws ecr get-login-password --region ap-southeast-1 | docker login --username AWS --password-stdin $REGISTRY

docker build -f services/api/Dockerfile -t $REGISTRY/ippt-api:latest .
# fill models/ first: pose.onnx is required, tcn_<station>.onnx, judge.onnx, versions.json optional
docker build -f services/rescore/Dockerfile -t $REGISTRY/ippt-rescore:latest .

docker push $REGISTRY/ippt-api:latest
docker push $REGISTRY/ippt-rescore:latest
```

Use immutable tags (a git SHA) rather than `latest` so a rollback is one parameter change. Both images were built locally
and their handlers import cleanly; they have not been run against real AWS.

### 8.4 🚨 Create the stack

```bash
cd infra
sam build
sam deploy --parameter-overrides \
  BudgetEmail=you@example.com \
  ApiImageUri=$REGISTRY/ippt-api:latest \
  RescoreImageUri=$REGISTRY/ippt-rescore:latest
```

`samconfig.toml` sets the stack name, region and `CAPABILITY_IAM`; `confirm_changeset = true` shows the plan and asks
before applying. Review the change set, then confirm.

**Outputs** (print with `aws cloudformation describe-stacks --stack-name ippt-rep-scoring --query "Stacks[0].Outputs"`):

| Output | Used for |
|--------|----------|
| `SiteUrl` | The CloudFront address of the app |
| `WebBucketName` | Where the built web app is uploaded |
| `ModelsBucketName` | Where `pose.onnx` is uploaded |
| `DistributionId` | Cache invalidation after an upload |
| `UserPoolId`, `UserPoolClientId` | `VITE_COGNITO_*` for the web build |

### 8.5 Run the database migrations on Neon

The deploy workflow does **not** run Alembic. Do it yourself after the first deploy and after every release that adds
a revision. Use the **direct** (non-pooled) Neon URL for migrations if your pooler is in transaction mode.

```bash
IPPT_DATABASE_URL='postgresql://…neon…' uv run --extra api alembic upgrade head
IPPT_DATABASE_URL='postgresql://…neon…' uv run --extra api alembic current --check-heads
```

Take a Neon branch or backup first. The migration guide and safe patterns are in `notebooks/alembic/`.

### 8.6 🚨 Publish the web app and the model

```bash
cd web
export VITE_COGNITO_USER_POOL_ID=<UserPoolId> VITE_COGNITO_CLIENT_ID=<UserPoolClientId>
npm ci && npm run build

aws s3 sync dist s3://<WebBucketName> --delete
aws cloudfront create-invalidation --distribution-id <DistributionId> --paths "/*"

aws s3 cp ../models/pose.onnx s3://<ModelsBucketName>/models/pose.onnx   # the model-release workflow does this too
```

The object key must be `models/pose.onnx`: CloudFront serves `/models/*` from the models bucket with no origin path,
and the bucket policy allows only that one object (`models/pose.onnx`), so other files in the bucket stay private. Test `https://<SiteUrl>/models/pose.onnx` after the first upload.

### 8.7 Automated deploys (GitHub Actions)

| Workflow | Trigger | What it does |
|----------|---------|--------------|
| `ci.yml` | Push, pull request | Python tests (with a Postgres service), ruff, mypy, web tests, OpenAPI drift check |
| `eval.yml` | Pull request touching `metrics/candidate.json`, `configs/gate.yaml` or `src/ippt/eval/` | Runs the eval gate and comments the table |
| `model-release.yml` | Manual | Pulls `models/pose.onnx` with DVC, checks the gate, copies it to the models bucket |
| `deploy.yml` | Manual or a `v*` tag | Runs Alembic migrations, builds and pushes both images, `sam build` + `sam deploy`, builds and publishes the web app |

`deploy.yml` signs in to AWS with **OIDC** (no stored keys). Create an IAM role that GitHub may assume, then add these
repository secrets:

| Secret | Value |
|--------|-------|
| `AWS_DEPLOY_ROLE_ARN` | ARN of the role GitHub assumes |
| `BUDGET_EMAIL` | Email for the budget alert |
| `DATABASE_URL` | Neon connection string used for migrations (stored as a secret, never printed) |
| `COGNITO_USER_POOL_ID`, `COGNITO_CLIENT_ID` | Stack outputs |
| `WEB_BUCKET`, `DISTRIBUTION_ID`, `MODELS_BUCKET` | Stack outputs |

The workflow builds and pushes the images to the ECR repositories `ippt-api` and `ippt-rescore` and runs the migrations,
so the deploy role also needs ECR push and S3 read on the models bucket. It cannot do the **first** deploy: the models
bucket comes from the stack, so create the stack by hand once (sections 8.3 to 8.6) and publish `pose.onnx` with
`model-release` before using it.

### 8.8 Check that it works

1. Open `SiteUrl`, create an account (the confirmation code arrives by email) and sign in.
2. `https://<SiteUrl>/api/health` returns OK.
3. Do a short Attempt. It appears in History.
4. Turn on re-score consent and upload a clip: after a minute a second, server-scored result appears
   (`source = rescore`). Logs: CloudWatch, log group of `RescoreFunction`.

### 8.9 Costs, safety and clean-up

- Budget alarm: $1/month. Clips expire after 30 days. Do not add EC2, SageMaker or a NAT gateway.
- Clips are stored only if the user opts in; deleting the account (`DELETE /me`) deletes their clips.
- 🚨 Tear everything down with `sam delete --stack-name ippt-rep-scoring` (buckets must be empty first; this deletes
  data, so back up first). Delete the SSM parameter and the ECR repositories separately.

---

## 9. Important commands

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
| 🚨 `make deploy` | `sam build` + `sam deploy` |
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

## 10. Troubleshooting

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
| Re-score never runs | Key not `clips/<user>/<attempt>.mp4\|webm`, or no consent | Check `consent_rescore` and the S3 key |

---

## 11. Known gaps (as of this writing)

Honest list of things that are not done or not proven, so nobody is surprised:

- **No real training run has been verified here.** Tests cover the training code on synthetic data only.
- **The new RepCount and `versions` stages have only run on synthetic data in tests**, never on the real dataset.
- **The learned judge** trains on synthetic Reps until Fault Recordings are labelled by two Raters.
- **`sam deploy`, Cognito, S3 and the updated `deploy.yml` have never run** against real AWS. Expect a shake-out deploy.
- Points tables are for male servicemen only and are marked unverified.

See also: [`code-guide.md`](./code-guide.md), [`SPEC.md`](../SPEC.md), [`GLOSSARY.md`](../GLOSSARY.md), [`docs/adr/`](./adr/).
