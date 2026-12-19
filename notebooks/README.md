# 📚 Framework Courses

Hands-on, mixed-level courses for the frameworks behind this project, in the style of
[simple-rag-langchain](https://github.com/sourangshupal/simple-rag-langchain). Every lesson has
🔰 BEGINNER and 🎓 INTERMEDIATE sections, learning objectives, a table of contents and practice exercises.

The courses are generic: you don't need to know this repo to follow them.

## 🗂️ Courses

| Course | Format | Lessons | Start here |
|--------|--------|---------|------------|
| 👁️ OpenCV | notebooks | 11 | [opencv/](./opencv/README.md) |
| 🔥 PyTorch | notebooks | 12 | [pytorch/](./pytorch/README.md) |
| 📦 ONNX & ONNX Runtime | notebooks | 10 | [onnx/](./onnx/README.md) |
| 🎯 Ultralytics YOLO | notebooks | 11 | [ultralytics/](./ultralytics/README.md) |
| 📈 MLflow | notebooks | 10 | [mlflow/](./mlflow/README.md) |
| 🗃️ DVC | notebooks | 10 | [dvc/](./dvc/README.md) |
| 🔭 Evidently | notebooks | 10 | [evidently/](./evidently/README.md) |
| 🛡️ Pydantic | notebooks | 10 | [pydantic/](./pydantic/README.md) |
| 🐘 SQLAlchemy + Alembic (PostgreSQL) | notebooks | 11 | [sqlalchemy/](./sqlalchemy/README.md) |
| 🧬 Alembic migrations (PostgreSQL) | notebooks | 11 | [alembic/](./alembic/README.md) |
| ☁️ boto3 + Mangum | notebooks | 10 | [boto3/](./boto3/README.md) |
| ⚡ FastAPI | Python scripts | 11 | [fastapi/](./fastapi/README.md) |

## 🚀 Quick Start

```bash
# From the repo root, with uv (recommended)
uv sync --all-extras --group notebooks
uv run --group notebooks jupyter notebook notebooks/

# Or with plain pip
pip install -r notebooks/requirements.txt
jupyter notebook notebooks/
```

### 🐘 Database lessons (SQLAlchemy, FastAPI lesson on databases)

They need PostgreSQL. A local one runs in Docker:

```bash
docker compose -f notebooks/docker-compose.yml up -d --wait   # postgres:17 on localhost:5433
cp notebooks/.env.example notebooks/.env                         # default URL matches the container
```

Any other Postgres works too: put its URL in `notebooks/.env` as `DATABASE_URL`. Each lesson works in its
own schema and drops it at the end, so re-running is safe.

## ✅ Checking the courses

```bash
make notebooks   # structure check + executes every notebook (on copies) + runs every FastAPI lesson
```

The notebooks are stored **without outputs**. Run them yourself and watch the results appear.

Everything runs on CPU. The Ultralytics course downloads small official weights and the tiny `coco8`
datasets the first time.

## 🐛 Troubleshooting

#### The notebook kernel dies with exit code 139 (PyTorch, Ultralytics, ONNX)

The courses run on CPU. Some machines (notably WSL with a CUDA build of PyTorch) crash when PyTorch
probes the GPU. Hide the GPU before starting Jupyter:

```bash
CUDA_VISIBLE_DEVICES="" jupyter notebook notebooks/
```

`make notebooks` already does this.
