# 📚 Alembic Notebooks - Complete Alembic Course

A hands-on course for learning **Alembic 1.16+**, the database migration tool for SQLAlchemy, on **PostgreSQL**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

How to change a database schema over time, safely and repeatably, from your first revision to production practice:

1. ✅ **Introduction & Fundamentals** - what a migration is, `alembic init`, revisions, the version table
2. ✅ **Project Setup & `env.py`** - templates, reading the URL from the environment, post-write hooks
3. ✅ **Writing Revisions by Hand** - the `op` toolbox, constraints, named indexes, `downgrade()`
4. ✅ **Autogenerate** - models vs database, `alembic check`, what autogenerate misses, `include_object`
5. ✅ **Essential Commands** - `current`, `history`, `heads`, `upgrade`/`downgrade`, `stamp`, `--check-heads`
6. ✅ **Safe Schema Changes on Live Tables** - NOT NULL in three steps, `CONCURRENTLY`, `lock_timeout`, expand/contract
7. ✅ **Data Migrations** - `bulk_insert`, `execute`, lightweight tables, batched backfills
8. ✅ **Branches & Merging** - multiple heads, `alembic merge`, `branch_labels`, `depends_on`
9. ✅ **Offline Mode & the Python API** - `--sql`, `alembic.command`, round-trip and drift tests
10. ✅ **End-to-End Project** - a small library service evolved over four releases
11. ✅ **Production & Best Practices** - CI checks, deploy flow, golden rules, common mistakes

---

## 📖 Course Structure

### 11 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | migrations, init, revisions, version table | 🔰 Beginner | 30 min |
| [02_Project_Setup_and_env_py.ipynb](./02_Project_Setup_and_env_py.ipynb) | templates, env.py, URL from environment, hooks | 🔰 Beginner | 45 min |
| [03_Writing_Revisions_by_Hand.ipynb](./03_Writing_Revisions_by_Hand.ipynb) | op.*, constraints, indexes, downgrade | 🔰 Beginner | 45 min |
| [04_Autogenerate.ipynb](./04_Autogenerate.ipynb) | autogenerate, check, renames, include_object | 🔰→🎓 | 45 min |
| [05_Essential_Commands.ipynb](./05_Essential_Commands.ipynb) | current, history, upgrade, stamp, check | 🔰→🎓 | 30 min |
| [06_Safe_Schema_Changes_on_Live_Tables.ipynb](./06_Safe_Schema_Changes_on_Live_Tables.ipynb) | locks, NOT NULL, CONCURRENTLY, enums | 🎓 Intermediate | 60 min |
| [07_Data_Migrations.ipynb](./07_Data_Migrations.ipynb) | bulk_insert, backfills, batches, idempotency | 🎓 Intermediate | 45 min |
| [08_Branches_and_Merging.ipynb](./08_Branches_and_Merging.ipynb) | heads, merge, branch labels, depends_on | 🎓 Intermediate | 45 min |
| [09_Offline_Mode_and_Python_API.ipynb](./09_Offline_Mode_and_Python_API.ipynb) | --sql, command API, migration tests | 🎓 Intermediate | 45 min |
| [10_End_to_End_Project.ipynb](./10_End_to_End_Project.ipynb) | full workflow over four releases | 🎓 Intermediate | 60 min |
| [11_Production_and_Best_Practices.ipynb](./11_Production_and_Best_Practices.ipynb) | CI, deploy flow, rules, mistakes | 🎓 Intermediate | 45 min |

**Total Course Time:** ~8 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- **PostgreSQL** (Docker is the easy way): these lessons never use SQLite
- Basic Python and basic SQL (`CREATE TABLE`, `ALTER TABLE`)

### 1. Install Dependencies

```bash
uv sync --all-extras --group notebooks
```

### 2. Start PostgreSQL and set the URL

```bash
docker compose -f notebooks/docker-compose.yml up -d --wait   # postgres:17 on localhost:5433
```

Copy the example env file in `notebooks/` to `notebooks/.env`: its default URL matches the container.
Any PostgreSQL works: put its URL in `notebooks/.env` as `DATABASE_URL`. The URL is never printed.

### 3. Start Jupyter from this folder

```bash
cd notebooks/alembic
uv run --group notebooks jupyter notebook
```

Open `01_Introduction_and_Fundamentals.ipynb` and work through the notebooks in order.

Each notebook builds its **own Alembic project** under `outputs/nbNN/` and works inside its **own schema**
(`alembic_NN`), which it drops at the end. Re-running from the top is always safe.

---

## 📁 Project Structure

```
alembic/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_Project_Setup_and_env_py.ipynb
├── ...
├── 11_Production_and_Best_Practices.ipynb
├── env_template.py                           # the env.py every lesson uses (explained in Notebook 02)
└── Generated during course:
    └── outputs/nbNN/                         # one throwaway Alembic project per notebook (git-ignored)
        ├── alembic.ini
        ├── models.py                         # only in lessons that use autogenerate
        └── migrations/ (env.py, versions/)
```

---

## 🎓 Learning Path

### For Beginners (New to migrations)

1. **Notebooks 01-03** - what a migration is, how to set up a project, how to write one by hand
2. **Notebook 05** - the commands you will type every day
3. **Notebook 04** - let Alembic draft revisions for you
4. **Skip** the 🎓 INTERMEDIATE sections on the first pass
5. **Notebook 10** - see the whole workflow once

### For Intermediate Students (Have used Alembic)

1. **Skim 01-05** for the options you did not know (`--check-heads`, hooks, `include_object`)
2. **Focus on 06-09** - live-table safety, data migrations, branches, testing
3. **Finish with 11** and turn its checklist into your own CI job

---

## 📚 Notebook Highlights

### Notebook 03: Writing Revisions by Hand
- `create_table`, `add_column`, `alter_column`, named constraints and indexes
- Proving constraints work against bad data
- A round trip (`downgrade base`, `upgrade head`) to test every `downgrade()`

### Notebook 04: Autogenerate
- A first revision from SQLAlchemy models
- `alembic check` as a CI gate
- The rename trap: autogenerate writes `drop` + `add`

### Notebook 06: Safe Schema Changes on Live Tables
- Which `ALTER TABLE` statements block other users
- `autocommit_block()` for `CREATE INDEX CONCURRENTLY` and `ALTER TYPE ... ADD VALUE`
- `SET LOCAL lock_timeout`, watched failing against a held lock

### Notebook 08: Branches & Merging
- How two developers create two heads, and the exact error you will see
- `alembic merge`, `branch_labels` and `depends_on`

### Notebook 09: Offline Mode & the Python API
- Capturing `upgrade --sql` into a file for review
- `command.check` as a pytest-style drift test

### Notebook 11: Production & Best Practices
- A revision linter built on `ScriptDirectory`
- Four CI checks, a GitHub Actions job, and a seven-step deploy flow

---

## 🐛 Troubleshooting

#### `RuntimeError: Set DATABASE_URL in notebooks/.env`

Create `notebooks/.env` from the example file and start the container (Quick Start step 2).

#### `Open this notebook from the notebooks/alembic folder`

The lessons copy `env_template.py` from the current folder. Start Jupyter inside `notebooks/alembic`.

#### `connection refused` on port 5433

The container is not running: `docker compose -f notebooks/docker-compose.yml up -d --wait`.
On WSL, if the pull fails with `docker-credential-desktop.exe: exec format error`, run it with `DOCKER_CONFIG`
pointing at a folder that holds a `config.json` containing `{}`.

#### A lesson was interrupted and left a schema behind

Re-run its first cell: the Setup cell drops and recreates the schema `alembic_NN`.

---

## 📚 Resources

- [Alembic documentation](https://alembic.sqlalchemy.org/)
- [Alembic cookbook](https://alembic.sqlalchemy.org/en/latest/cookbook.html)
- [SQLAlchemy 2.0 documentation](https://docs.sqlalchemy.org/en/20/)
- [PostgreSQL: explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html)

---

Happy migrating! 🚀
