# 📚 FastAPI Lessons - Complete FastAPI Course

A comprehensive, hands-on course for learning **FastAPI** with **FastAPI 0.167+**.

Perfect for **mixed-level classes** with beginners and intermediate students!

## 🎯 What You'll Learn

This course teaches you how to build, secure, test and ship a **REST API backed by PostgreSQL** from scratch:

1. ✅ **Introduction & Fundamentals** - your first app, routes, JSON and auto docs
2. ✅ **Path & Query Parameters** - reading input from the URL, with validation
3. ✅ **Request Bodies & Pydantic Models** - typed, validated JSON input
4. ✅ **Response Models & Status Codes** - shaping, filtering and documenting output
5. ✅ **Dependencies** - `Depends`, shared logic, `yield` setup/teardown
6. ✅ **Errors & Exception Handlers** - `HTTPException`, custom errors, 422s and 500s
7. ✅ **Middleware & CORS** - timing headers, request IDs, browsers on other origins
8. ✅ **Authentication with OAuth2 & JWT** - password flow, tokens, current user, roles
9. ✅ **Databases with SQLAlchemy & PostgreSQL** - sessions, CRUD, JSONB, upserts
10. ✅ **Background Tasks, Lifespan & Testing** - fire-and-forget work, startup/shutdown, pytest
11. ✅ **Production & Best Practices** - routers, settings, logging, health checks, deployment

---

## 📖 Course Structure

### 11 Progressive Lessons

| Lesson | Topic | Level | Duration |
|----------|-------|-------|----------|
| [01_introduction_and_fundamentals.py](./01_introduction_and_fundamentals.py) | FastAPI app, routes, HTTP methods, async, /docs | 🔰 Beginner | 45 min |
| [02_path_and_query_parameters.py](./02_path_and_query_parameters.py) | path params, query params, Path, Query, Enum | 🔰 Beginner | 45 min |
| [03_request_bodies_and_pydantic_models.py](./03_request_bodies_and_pydantic_models.py) | BaseModel, Field, nested models, validators | 🔰 Beginner | 45 min |
| [04_response_models_and_status_codes.py](./04_response_models_and_status_codes.py) | response_model, status codes, Response classes | 🔰→🎓 | 45 min |
| [05_dependencies.py](./05_dependencies.py) | Depends, classes, sub-dependencies, yield | 🔰→🎓 | 60 min |
| [06_errors_and_exception_handlers.py](./06_errors_and_exception_handlers.py) | HTTPException, custom handlers, 422, 500 | 🔰→🎓 | 45 min |
| [07_middleware_and_cors.py](./07_middleware_and_cors.py) | http middleware, CORS, GZip, middleware order | 🎓 Intermediate | 45 min |
| [08_authentication_with_oauth2_and_jwt.py](./08_authentication_with_oauth2_and_jwt.py) | OAuth2 password flow, PyJWT, roles | 🎓 Intermediate | 60 min |
| [09_databases_with_sqlalchemy_and_postgres.py](./09_databases_with_sqlalchemy_and_postgres.py) | SQLAlchemy 2.x, sessions, CRUD, JSONB, upsert | 🎓 Intermediate | 60 min |
| [10_background_tasks_lifespan_and_testing.py](./10_background_tasks_lifespan_and_testing.py) | BackgroundTasks, lifespan, TestClient, overrides | 🎓 Intermediate | 60 min |
| [11_production_and_best_practices.py](./11_production_and_best_practices.py) | APIRouter, pydantic-settings, logging, deployment | 🎓 Intermediate | 60 min |

**Total Course Time:** ~9 hours of hands-on learning

---

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- No running server or API keys — every lesson calls itself with `TestClient` and exits
- **Docker** for Lesson 09 (PostgreSQL). No SQLite anywhere: you learn the real dialect.
- Basic Python knowledge

### 1. Install Dependencies

```bash
pip install -r ../requirements.txt   # fastapi, httpx, sqlalchemy, psycopg, pyjwt, python-multipart, ...
```

### 2. Run Lesson 01

```bash
python 01_introduction_and_fundamentals.py
```

### 3. Start PostgreSQL before Lesson 09

```bash
docker compose -f ../docker-compose.yml up -d --wait   # postgres:17 on localhost:5433
cp ../.env.example ../.env                              # DATABASE_URL matches the container
```

Any Postgres works: put its URL in `notebooks/.env` as `DATABASE_URL=postgresql://…`.
Lesson 09 creates its own schema `fastapi_09` and drops it when it finishes, so you can re-run it.

### 4. Work through the lessons in order

Read each script top to bottom, run it, and compare the printed output with the code.

---

## 📁 Project Structure

```
fastapi/
├── 01_introduction_and_fundamentals.py          # Start here!
├── 02_path_and_query_parameters.py
├── 03_request_bodies_and_pydantic_models.py
├── 04_response_models_and_status_codes.py
├── 05_dependencies.py
├── 06_errors_and_exception_handlers.py
├── 07_middleware_and_cors.py
├── 08_authentication_with_oauth2_and_jwt.py
├── 09_databases_with_sqlalchemy_and_postgres.py  # needs Postgres (Docker)
├── 10_background_tasks_lifespan_and_testing.py
├── 11_production_and_best_practices.py
└── Generated during course:
    └── nothing on disk — Lesson 09's tables live in the Postgres schema fastapi_09 (dropped at the end)
```

---

## 🎓 Learning Path

### For Beginners (New to FastAPI)

1. **Start with Lesson 01** - see how little code an API needs
2. **Work through 02-06** - inputs, outputs, dependencies and errors
3. **Practice exercises** in each lesson before moving forward
4. **Skip advanced sections** (marked 🎓 INTERMEDIATE) on first pass
5. **Complete Lesson 09** - a real CRUD API on PostgreSQL
6. **Return to advanced sections** later

### For Intermediate Students (Have FastAPI experience)

1. **Skim Lesson 01** - review app setup and auto docs
2. **Focus on Lessons 05-11** - Advanced concepts
3. **Complete all 🎓 INTERMEDIATE sections**
4. **Try practice exercises** at the end of each lesson

---

## 📚 Lesson Highlights

### Lesson 01: Introduction & Fundamentals
- Creating a `FastAPI()` app and your first route
- HTTP methods and what a handler may return
- `def` vs `async def`
- The OpenAPI schema, `/docs` and `/redoc`
- Calling your API with `TestClient`

### Lesson 02: Path & Query Parameters
- Path parameters with type conversion
- Enum path parameters and route order
- Optional, required and default query parameters
- Validation with `Path()` and `Query()` + `Annotated`
- List query parameters and Pydantic query models

### Lesson 03: Request Bodies & Pydantic Models
- Declaring a body with `BaseModel`
- `Field` constraints, nested models and lists
- Mixing body, path and query parameters; `Body(embed=True)`
- `field_validator` / `model_validator`

### Lesson 04: Response Models & Status Codes
- `response_model` and return annotations to filter output
- Separate input / output models (never leak a password)
- Status codes, `status` constants, 201 and 204
- `JSONResponse`, headers and documenting extra responses

### Lesson 05: Dependencies
- `Depends()` functions and classes
- Sub-dependencies and per-request caching
- `yield` dependencies for setup/teardown
- Path-operation and app-wide dependencies

### Lesson 06: Errors & Exception Handlers
- `HTTPException` with details and headers
- Custom exception classes and handlers
- Reshaping 422 validation errors
- A safe catch-all for unexpected 500s

### Lesson 07: Middleware & CORS
- `@app.middleware("http")`: timing and request-ID headers
- `CORSMiddleware` and preflight requests
- `GZipMiddleware`, `TrustedHostMiddleware`
- Middleware order

### Lesson 08: Authentication with OAuth2 & JWT
- Hashing passwords with the standard library
- `OAuth2PasswordBearer` and the `/token` endpoint
- Issuing and verifying JWTs with PyJWT, expiry
- `get_current_user` and role checks

### Lesson 09: Databases with SQLAlchemy & PostgreSQL
- Engine, `DATABASE_URL` and a schema per lesson
- SQLAlchemy 2.x typed models and a session dependency
- CRUD endpoints, pagination, 404 and 409
- Postgres features: `JSONB`, `ON CONFLICT` upsert, `RETURNING`

### Lesson 10: Background Tasks, Lifespan & Testing
- `BackgroundTasks` for work after the response
- `lifespan` for startup/shutdown resources
- `TestClient` as a context manager
- `app.dependency_overrides` and pytest-style tests

### Lesson 11: Production & Best Practices
- `APIRouter` and project layout
- Settings with `pydantic-settings`
- Structured logging and health checks
- `fastapi run`, workers, Docker and other deployment notes

---

## 🎯 What Makes This Course Special

✅ **Mixed-Level Approach**
- Clear markers for BEGINNER (🔰) and INTERMEDIATE (🎓) sections
- Detailed comments explain every line

✅ **Runs Anywhere**
- CPU only, no accounts or API keys, no running server — each lesson demos itself
- Real PostgreSQL in Docker for the database lesson, never SQLite

✅ **Hands-On Learning**
- Practice exercises at end of each lesson
- Incremental complexity, ending in production patterns

---

## 🐛 Troubleshooting

### Common Issues & Solutions

#### 1. "Module not found" errors

```bash
pip install --upgrade -r ../requirements.txt
python -c "import fastapi; print(fastapi.__version__)"
```

#### 2. `RuntimeError: The starlette.testclient module requires the httpx package`

`TestClient` needs `httpx`:

```bash
pip install httpx
```

#### 3. Lesson 09: `⚠️ Set DATABASE_URL in notebooks/.env` or "connection refused"

Start the container and create the env file:

```bash
docker compose -f ../docker-compose.yml up -d --wait
cp ../.env.example ../.env
```

On WSL, if the pull fails with `docker-credential-desktop.exe: exec format error`, run it with an empty Docker config:

```bash
mkdir -p /tmp/dockercfg && echo '{}' > /tmp/dockercfg/config.json
DOCKER_CONFIG=/tmp/dockercfg docker compose -f ../docker-compose.yml up -d --wait
```

#### 4. A route returns the wrong handler (e.g. `/users/me` hits `/users/{user_id}`)

Routes match in declaration order. Declare fixed paths **before** paths with parameters.

#### 5. `422 Unprocessable Content`

FastAPI rejected the input. Print `response.json()["detail"]` — each error names the field (`loc`) and why it failed (`msg`).

---

## 📚 Additional Resources

- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy 2.x ORM quick start](https://docs.sqlalchemy.org/en/20/orm/quickstart.html)
- [PyJWT documentation](https://pyjwt.readthedocs.io/)
- [Pydantic documentation](https://docs.pydantic.dev/)
