# Running the project

Step-by-step instructions: from a fresh machine to tests, training, models and AWS. Each section says what you
need, what to type, and how to know it worked.

If you only want to **run the tests**, read sections 1–3. If you want to **train models**, add sections 4–6.

The web app, API, database and AWS deployment are not on this branch. Their guide is this same file on the
`deployment` branch.

> **Not an official IPPT tool.** The points tables are unverified (see `README.md`).

---

## 0. What you can do on which machine

| Goal | Needs | Time |
|------|-------|------|
| Run tests | Any laptop | 15 min |
| Score a video on your machine | The above + a `pose.onnx` model | +10 min |
| Fine-tune the pose model | NVIDIA GPU (the project was built on an RTX 4060, 8 GB) + datasets | hours |

No GPU and no datasets are needed for the tests: they use synthetic data (`src/ippt/data/synth.py`).

---

## 1. Install the tools

| Tool | Version | Used for | Check |
|------|---------|----------|-------|
| Python | 3.12+ | Everything in `src/` and `services/` | `python3 --version` |
| [uv](https://docs.astral.sh/uv/) | recent | Python environments and commands | `uv --version` |
| Git | any | Source control | `git --version` |

On **WSL**, keep the repository inside the Linux file system (`/home/<you>/…`), not under `/mnt/c`.

---

## 2. Get the code and install dependencies

```bash
git clone <repository-url> ippt-rep-scoring
cd ippt-rep-scoring

# core + serving extras (enough for tests and video scoring)
uv sync --extra serve
```

Optional Python extras:

| Extra | Adds | When you need it |
|-------|------|------------------|
| `serve` | `onnxruntime`, OpenCV | Scoring videos |
| `train` | PyTorch, Ultralytics, MLflow, DVC, Evidently | Training, evaluation, `dvc` commands |

`make` targets that need an extra (training, DVC) add it for you with `uv run --extra train …`.

---

## 3. Run the tests

```bash
make test         # pytest  (hides the GPU: the tests are CPU-only)
make lint         # ruff + mypy
```

**Success looks like:** both finish with exit code 0 (a few torch tests are skipped if `torch` is not installed).

```bash
uv run pytest tests/test_scoring.py -q          # one file
uv run pytest -k "points" -q                    # tests matching a word
```

---

## 4. Configuration

All scoring numbers and training settings live in `configs/`: see [`code-guide.md`](./code-guide.md) (section 4).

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
| Pose (YOLO26n-pose) | `models/pose.onnx` | **Yes**, for video scoring | `train_pose`, `export` |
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

### 6.5 Retraining later

```bash
make retrain      # dvc repro train_pose train_segmenter train_segmenter_sit_up evaluate, then the eval gate (GPU)
```

Retraining is manual, after a drift alarm or monthly. Opt-in clips are **not** pulled into training yet (clips are
uploaded with `consent_rescore`; training would need `consent_training` and a labelling stage).

---

## 7. Important commands

### `make` targets

| Command | What it does |
|---------|--------------|
| `make test` | Python tests (CPU only) |
| `make lint` | `ruff check` + `mypy src` |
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
| `uv run python scripts/drift_report.py ref.json cur.json` | Compare reference and recent metrics; exit 1 on drift |

---

## 8. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| Python crashes (segfault) when importing torch | WSL2 and a CUDA wheel | Prefix commands with `CUDA_VISIBLE_DEVICES=` (`make test` already does) |
| `FileNotFoundError: models/pose.onnx` | No model | Section 6.2 or 6.3 |
| `dvc repro` stops on a missing file | Raw datasets absent | Section 5 |
| Files named `*:Zone.Identifier` appear | Windows downloads under WSL | Delete them; never commit them |

---

## 9. Known gaps (as of this writing)

- **No real training run has been verified here.** Tests cover the training code on synthetic data only.
- **The new RepCount and `versions` stages have only run on synthetic data in tests**, never on the real dataset.
- **The learned judge** trains on synthetic Reps until Fault Recordings are labelled by two Raters.
- Points tables are for male servicemen only and are marked unverified.

See also: [`code-guide.md`](./code-guide.md), [`SPEC.md`](../SPEC.md), [`GLOSSARY.md`](../GLOSSARY.md), [`docs/adr/`](./adr/).
