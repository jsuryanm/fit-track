# 📚 SQLAlchemy Notebooks - Complete SQLAlchemy Course

A comprehensive, hands-on course for learning **SQLAlchemy** and **Alembic** on **PostgreSQL** with **SQLAlchemy 2.1+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to talk to a real PostgreSQL database from Python, from your first query to production-ready migrations, from scratch:

1. ✅ **Introduction & Fundamentals** - engines, connections, `text()` and bound parameters
2. ✅ **Core Tables & Expressions** - `Table`, `MetaData` and the SQL expression language
3. ✅ **ORM Declarative Models** - `DeclarativeBase`, `Mapped[]` and `mapped_column()`
4. ✅ **Sessions & Unit of Work** - object states, flush vs commit, identity map
5. ✅ **Querying with select()** - filters, joins, aggregates, subqueries, window functions
6. ✅ **Relationships & Loading** - one-to-many, many-to-many, lazy vs eager loading
7. ✅ **Postgres Types & Upsert** - JSONB, ARRAY, UUID, enums, `ON CONFLICT`, `RETURNING`
8. ✅ **Transactions & Concurrency** - isolation levels, savepoints, row locks, retries
9. ✅ **Migrations with Alembic** - revisions, autogenerate, upgrade/downgrade
10. ✅ **End-to-End Project** - a small shop backend: models, services and reports
11. ✅ **Production & Best Practices** - pooling, N+1 detection, indexes and `EXPLAIN`

---

## 📖 Course Structure

### 11 Progressive Notebooks

| Notebook | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_Introduction_and_Fundamentals.ipynb](./01_Introduction_and_Fundamentals.ipynb) | engine, connection, text(), bound parameters, results | 🔰 Beginner | 45 min |
| [02_Core_Tables_and_Expressions.ipynb](./02_Core_Tables_and_Expressions.ipynb) | MetaData, Table, Column, insert/select/update/delete, reflection | 🔰 Beginner | 45 min |
| [03_ORM_Declarative_Models.ipynb](./03_ORM_Declarative_Models.ipynb) | DeclarativeBase, Mapped, mapped_column, constraints, defaults | 🔰 Beginner | 45 min |
| [04_Sessions_and_Unit_of_Work.ipynb](./04_Sessions_and_Unit_of_Work.ipynb) | Session, sessionmaker, object states, flush, identity map, rollback | 🔰→🎓 | 50 min |
| [05_Querying_with_Select.ipynb](./05_Querying_with_Select.ipynb) | select(), where, joins, group_by, subqueries, CTEs, window functions | 🔰→🎓 | 60 min |
| [06_Relationships_and_Loading.ipynb](./06_Relationships_and_Loading.ipynb) | relationship(), back_populates, cascades, many-to-many, selectinload, joinedload | 🎓 Intermediate | 60 min |
| [07_Postgres_Types_and_Upsert.ipynb](./07_Postgres_Types_and_Upsert.ipynb) | JSONB, ARRAY, UUID, Enum, ON CONFLICT, RETURNING | 🎓 Intermediate | 60 min |
| [08_Transactions_and_Concurrency.ipynb](./08_Transactions_and_Concurrency.ipynb) | isolation levels, savepoints, FOR UPDATE, SKIP LOCKED, retries | 🎓 Intermediate | 60 min |
| [09_Migrations_with_Alembic.ipynb](./09_Migrations_with_Alembic.ipynb) | alembic init, env.py, autogenerate, upgrade, downgrade, offline SQL | 🎓 Intermediate | 60 min |
| [10_End_to_End_Project.ipynb](./10_End_to_End_Project.ipynb) | shop models, services, locking, upsert, reports | 🎓 Intermediate | 75 min |
| [11_Production_Best_Practices.ipynb](./11_Production_Best_Practices.ipynb) | pooling, pool_pre_ping, N+1, indexes, EXPLAIN, bulk inserts, timeouts | 🎓 Intermediate | 60 min |

**Total Course Time:** ~10 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- **Docker** (for a local PostgreSQL 17 server) — or any PostgreSQL 14+ you can reach
- No GPU needed — everything runs on CPU
- Basic Python and basic SQL knowledge

### 1. Install Dependencies

```bash
pip install -r ../requirements.txt
```

### 2. Start PostgreSQL and set `DATABASE_URL`

```bash
docker compose -f ../docker-compose.yml up -d --wait   # postgres:17 on port 5433
cp ../.env.example ../.env                             # default URL matches the container
```

Every notebook reads `DATABASE_URL` from `notebooks/.env` with `python-dotenv` and never prints it.
A hosted Postgres URL (RDS, Neon, …) works too: paste it into `.env` instead.

### 3. Start Jupyter

```bash
jupyter notebook
```

### 4. Begin with Notebook 01

Open `01_Introduction_and_Fundamentals.ipynb` and work through the notebooks in order.

> 🧹 Each notebook works in its own schema (`sqla_01` … `sqla_11`). It recreates the schema at the start and
> drops it in its last code cell, so you can re-run any notebook as often as you like.

---

## 📁 Project Structure

```
sqlalchemy/
├── 01_Introduction_and_Fundamentals.ipynb    # Start here!
├── 02_Core_Tables_and_Expressions.ipynb
├── 03_ORM_Declarative_Models.ipynb
├── 04_Sessions_and_Unit_of_Work.ipynb
├── 05_Querying_with_Select.ipynb
├── 06_Relationships_and_Loading.ipynb
├── 07_Postgres_Types_and_Upsert.ipynb
├── 08_Transactions_and_Concurrency.ipynb
├── 09_Migrations_with_Alembic.ipynb
├── 10_End_to_End_Project.ipynb
├── 11_Production_Best_Practices.ipynb
└── Generated during course:
    └── nothing on disk — tables live in Postgres schemas sqla_01 … sqla_11,
        and Notebook 09's Alembic project lives in a temporary directory
```

---

## 🎓 Learning Path

### For Beginners (New to SQLAlchemy)

1. **Start with Notebook 01** - learn how Python talks to Postgres at all
2. **Work through 02-05** - Core, the ORM, sessions and queries
3. **Practice exercises** in each notebook before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Notebook 10** - build a small shop backend end to end
6. **Return to advanced sections** later

### For Intermediate Students (Have SQLAlchemy experience)

1. **Skim Notebook 01** - review the 2.x style (`select()`, `Mapped[]`, `engine.begin()`)
2. **Focus on Notebooks 06-11** - Advanced concepts
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each notebook

---

## 📚 Notebook Highlights

### Notebook 01: Introduction & Fundamentals
- What an ORM is and when you need one
- The `Engine` and the connection URL (`postgresql+psycopg://`)
- Running raw SQL with `text()` and **bound parameters**
- `engine.connect()` vs `engine.begin()` and reading `Result` objects

### Notebook 02: Core Tables & Expressions
- `MetaData`, `Table` and `Column` with Postgres types
- `insert()`, `select()`, `update()`, `delete()` as Python objects
- Seeing the SQL that SQLAlchemy compiles
- Reflecting tables that already exist

### Notebook 03: ORM Declarative Models
- `DeclarativeBase` and type-annotated `Mapped[]` columns
- Nullable vs required, defaults vs `server_default`
- Unique, check and composite constraints
- Mixins for shared columns such as timestamps

### Notebook 04: Sessions & Unit of Work
- `Session` and `sessionmaker` as context managers
- Object states: transient, pending, persistent, detached
- Flush vs commit, autoflush and the identity map
- Rolling back after an error

### Notebook 05: Querying with select()
- Filtering, ordering and pagination
- Joins and aggregates with `func`
- Subqueries and CTEs
- Window functions such as `rank()`

### Notebook 06: Relationships & Loading
- One-to-many with `relationship()` and `back_populates`
- Cascades and `delete-orphan`
- Many-to-many with an association table
- Lazy, `selectinload` and `joinedload` loading strategies

### Notebook 07: Postgres Types & Upsert
- `JSONB` columns and JSON operators
- `ARRAY` columns and `contains`/`any`
- `UUID` primary keys and Postgres `ENUM`s
- `INSERT … ON CONFLICT` upserts and `RETURNING`

### Notebook 08: Transactions & Concurrency
- Atomicity and `engine.begin()` / `session.begin()`
- Savepoints with `begin_nested()`
- Isolation levels and serialization failures
- Row locks with `FOR UPDATE`, `NOWAIT` and `SKIP LOCKED`; retry loops

### Notebook 09: Migrations with Alembic
- Why `create_all()` is not a migration tool
- An Alembic project with `version_table_schema`
- Autogenerating, upgrading and downgrading revisions
- Offline SQL scripts for review

### Notebook 10: End-to-End Project
- A small shop: customers, products, orders and order items
- Service functions with stock checks and row locks
- Product catalogue sync with upsert
- Sales reports with aggregates and window functions

### Notebook 11: Production & Best Practices
- Connection pooling and `pool_pre_ping`
- Spotting N+1 queries with an event listener
- Indexes and reading `EXPLAIN ANALYZE`
- Bulk inserts, statement timeouts and streaming results

---

## 🎯 What Makes This Course Special

✅ **Mixed-Level Approach**
- Clear markers for BEGINNER (🔰) and INTERMEDIATE (🎓) sections
- Detailed comments explain every line

✅ **Real PostgreSQL, Not SQLite**
- Everything runs on a local Postgres in Docker, so you learn the dialect you will deploy
- CPU only, no accounts or API keys, synthetic data

✅ **Hands-On Learning**
- Practice exercises at end of each notebook
- Incremental complexity, ending in a complete project

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "Module not found" errors

```bash
pip install --upgrade -r ../requirements.txt
python -c "import sqlalchemy, alembic, psycopg; print(sqlalchemy.__version__, alembic.__version__)"
```

#### 2. `RuntimeError: ⚠️ Set DATABASE_URL in notebooks/.env`

The notebook could not find the URL. Copy the example file and check it is in `notebooks/`, not in `notebooks/sqlalchemy/`:

```bash
cp ../.env.example ../.env
```

#### 3. `connection refused` on port 5433

The container is not running. Start it and wait until it is healthy:

```bash
docker compose -f ../docker-compose.yml up -d --wait
docker ps --filter name=courses-postgres
```

On WSL, if the image pull fails with `docker-credential-desktop.exe: exec format error`, run the command with
`DOCKER_CONFIG` pointing at an empty temp directory that contains a `config.json` of `{}`.

#### 4. `NoSuchModuleError: Can't load plugin: sqlalchemy.dialects:postgres`

Your URL starts with `postgres://`. SQLAlchemy needs `postgresql://` (the notebooks then switch it to
`postgresql+psycopg://` for you).

#### 5. A notebook stopped half-way and left tables behind

Just run it again: the setup cell drops and recreates its schema. To clean everything by hand:

```sql
DROP SCHEMA sqla_05 CASCADE;  -- one per notebook
```

---

## 📚 Additional Resources

- [SQLAlchemy 2.1 documentation](https://docs.sqlalchemy.org/en/21/)
- [SQLAlchemy Unified Tutorial](https://docs.sqlalchemy.org/en/21/tutorial/index.html)
- [Alembic documentation](https://alembic.sqlalchemy.org/en/latest/)
- [PostgreSQL documentation](https://www.postgresql.org/docs/current/)
