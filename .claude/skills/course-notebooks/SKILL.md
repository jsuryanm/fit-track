---
name: course-notebooks
description: Use when creating or extending teaching/course material for a library or framework — a numbered series of Jupyter notebooks (or tutorial .py scripts) in this repo's `notebooks/` folder, in the style of sourangshupal/simple-rag-langchain with emoji headings, 🔰 BEGINNER / 🎓 INTERMEDIATE sections, learning objectives, TOC and exercises. Also use when asked for "a notebook like the others", a course README, or a lesson for opencv, pytorch, onnx, ultralytics, mlflow, dvc, evidently, pydantic, sqlalchemy, boto3 or fastapi.
---

# Course notebooks

Course series live in `notebooks/<framework>/`. Each one is 10–12 numbered notebooks plus a `README.md`, written in one house style copied from https://github.com/sourangshupal/simple-rag-langchain. Notebooks are committed **without outputs**: learners run them. They are still executed once to prove they run.

You don't need to fetch the reference repo. Its style is captured in `references/notebook-template.md`. Read that file before writing your first notebook. It has the exact cell sequence and a complete worked example.

## Workflow

1. **Plan the series before writing any notebook.** Write `notebooks/<framework>/README.md` from `references/readme-template.md` first, so every notebook number, title and "Next:" link is fixed up front. Order the series like the reference: 01 Introduction & Fundamentals, then core concepts, then intermediate patterns, then one complete end-to-end project, and last production and best practices. If the README already exists, read it and follow it. Don't invent titles.
2. **Check the current API in Context7 before writing code.** Use `resolve-library-id`, then `query-docs` with the installed version (`importlib.metadata.version(...)`) for the APIs the notebook teaches. Your memory of these libraries may be a version or two old, and a course that teaches deprecated calls teaches habits learners must later unlearn. Prefer the documented current form (for example `lifespan` over `@app.on_event`, `model_dump()` over `.dict()`, `datetime.now(UTC)` over `utcnow()`). When a deprecated form is worth knowing, show it only as a ❌ BAD fenced example in markdown, never as code that runs.
3. **Write each notebook as a percent-format `.py` source** in a scratch directory, not in `notebooks/`. Follow the template's cell sequence. The first-cell header line is exactly `**<Framework> <version>+ | Mixed Level Class**`, with nothing appended, so every notebook in every series matches.
4. **Convert:** `python .claude/skills/course-notebooks/scripts/py_to_ipynb.py SRC.py notebooks/<fw>/NN_Title.ipynb`
5. **Check structure:** `python .claude/skills/course-notebooks/scripts/check_notebook.py notebooks/<fw>/NN_Title.ipynb`
6. **Execute with a real kernel, then check for deprecations.** Write to a throwaway directory so the committed file stays clean:
   `uv run --all-extras --group notebooks jupyter nbconvert --to notebook --execute --output-dir /tmp/notebooks-run/<fw> notebooks/<fw>/NN_Title.ipynb`
   `python .claude/skills/course-notebooks/scripts/check_deprecations.py /tmp/notebooks-run/<fw>/NN_Title.ipynb`
   The second command fails on any DeprecationWarning, PendingDeprecationWarning or FutureWarning the lesson's own code triggers. Fix it by looking up the replacement in Context7, not by silencing warnings.
   Running the code cells with plain `python` is not the same thing. Notebook-only syntax (`!shell`, `%magic`, top-level `await`) and display behaviour only show up in a kernel.
7. **Lint:** `uv run ruff check notebooks/<fw>/` must pass (the repo's ruff config lints `.ipynb`). The usual failure is import sorting in the `# Setup` cell. Fix it in the source and re-convert.
8. Fix the source, re-run steps 4–7, then delete the scratch `.py` files. The `.ipynb` is the only artefact.

A notebook is done when steps 5, 6 and 7 all pass, with no deprecation hits. For script lessons, step 6 is `uv run --all-extras --group notebooks python -W error::DeprecationWarning:__main__ -W error::FutureWarning:__main__ NN_….py` (exit 0).

## Generic examples, not this repo's domain

The courses teach the framework to anyone, so examples use everyday domains: shop items, books, users, sensors, weather, students and grades. This repo's AGENTS.md asks for GLOSSARY terms in code and docs, but that rule covers the ippt product, not `notebooks/`. Don't use IPPT, push-ups and sit-ups, Attempts, Reps, Stations or Subjects in course material. A learner outside this project would find them confusing.

## Size and scope

- Aim for **16–30 cells**, with about as many markdown cells as code cells. The checker rejects more than 40. A notebook that wants more sections is really two notebooks. Move the extra topic to its own number in the series plan rather than cramming it in.
- 4–8 taught sections, plus Comparison & Best Practices, plus Summary & Exercises.
- Each code cell should run in seconds on CPU. Use synthetic or built-in data, tiny models, 1 epoch and small image sizes.

## Per-series notes

| Series | Data / runtime |
|---|---|
| pydantic | pure Python |
| opencv | draw synthetic images with `cv2`; no downloads |
| pytorch, onnx | tiny models on synthetic tensors; onnx series exports its own torch model |
| ultralytics | `yolo11n-pose.pt` + `coco8-pose` auto-download; `epochs=1, imgsz=160, device="cpu"` |
| mlflow | local file store under the series folder (`mlflow.set_tracking_uri("file:./mlruns")`) |
| dvc | `!` shell cells inside a `tempfile.mkdtemp()` repo; local directory remote |
| evidently | synthetic pandas DataFrames; save reports as HTML under `outputs/` |
| sqlalchemy (+alembic) | **Postgres in Docker, never SQLite**. See "Database lessons" below. Plain Postgres features (JSONB, ARRAY, `ON CONFLICT` upsert, `RETURNING`); Alembic project in a temp dir |
| boto3 (+mangum) | `botocore.stub.Stubber`. No AWS account and no moto. |
| fastapi | **scripts, not notebooks**: follow `references/script-template.md`; verify with `uv run --all-extras python NN_….py` (exit 0) and ruff |

## Database lessons (sqlalchemy series, FastAPI DB lessons)

The user wants real Postgres, not SQLite, so a lesson that runs only on SQLite teaches the wrong dialect. Every database lesson connects to Postgres:

- **Server:** a local Docker container, `docker compose -f notebooks/docker-compose.yml up -d --wait` (postgres:17 on port 5433). If the pull fails with `docker-credential-desktop.exe: exec format error` (WSL), run it with `DOCKER_CONFIG` pointed at a temp dir containing `{}`.
- **URL:** `load_dotenv()` then `os.environ["DATABASE_URL"]`, which is set in `notebooks/.env` (gitignored; copy `notebooks/.env.example`, whose default matches the container). If it is missing, raise a clear `RuntimeError("⚠️ Set DATABASE_URL in notebooks/.env — see README")`. Never print the URL, because real ones contain passwords.
- **Driver:** swap the scheme `postgresql://` to `postgresql+psycopg://` (psycopg 3 is installed) and keep any query string. That way a hosted URL (Neon, RDS) also works unchanged.
- **Isolation:** each lesson owns one schema, `<series>_<NN>` (e.g. `sqla_05`, `fastapi_09`), so lessons never clash and can be re-run. Create it with `CREATE SCHEMA IF NOT EXISTS`, put models on `MetaData(schema=...)`, call `drop_all()` before `create_all()`, and end with a cleanup cell or block that runs `DROP SCHEMA … CASCADE`. Alembic uses `version_table_schema`.
- **Engine:** `create_engine(url, pool_pre_ping=True)`.
- If the container isn't reachable, report that the database lessons were not executed. Don't fall back to SQLite.

Generated artefacts go under the series folder (`outputs/`, `mlruns/`, …) and are listed in the README's Project Structure. Add them to `notebooks/.gitignore`.

## Common mistakes

| Mistake | Fix |
|---|---|
| Embellished header line (`… \| Runs on CPU only`) | Exact `**X Y+ \| Mixed Level Class**`; put CPU notes in the README |
| "Next: Notebook 04 - …" title made up | Plan the README first, then copy the titles from it |
| 45+ cells | Split the topic across two numbers in the series plan |
| Verified by `exec`-ing cell sources | Use `nbconvert --execute` |
| Outputs saved in the committed file | Execute into `--output-dir /tmp/…` only |
| Reference repo fetched again | Not needed. Everything is in `references/` |
| `warnings.filterwarnings("ignore")` to pass the deprecation check | Replace the deprecated call; the check exists so learners see current APIs |
