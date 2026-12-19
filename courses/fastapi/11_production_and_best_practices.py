"""
# 🚢 Lesson 11: Production & Best Practices

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 11_production_and_best_practices.py

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Split an app into modules with **APIRouter** (prefix, tags, shared dependencies)
2. Load configuration from the environment with **pydantic-settings**
3. Write **structured logs** with a request ID for every request
4. Add **health and readiness** endpoints for load balancers and orchestrators
5. Version your API and build it with an **app factory**
6. Know how to **deploy**: `fastapi run`, workers, Docker, reverse proxies

---

## 📖 Table of Contents
1. Setup & Helper
2. Settings from the Environment ⚙️
3. Logging 📜
4. Project Layout with APIRouter 🗂️
5. Health Checks 🩺
6. Versioning & the App Factory 🏭
7. Deployment Notes 🚀
8. Comparison & Best Practices
9. Summary & Exercises
"""

import json
import logging
import sys
import time
import uuid
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import Annotated, Literal

import httpx
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

# =============================================================================
# 1. Setup & Helper
# =============================================================================
# 🔰 BEGINNER: Same helper as every lesson.


def show(client: TestClient, method: str, url: str, **kw) -> httpx.Response:
    response = client.request(method, url, **kw)
    mark = "✅" if response.is_success else "❌"
    try:
        body = response.json()
    except ValueError:  # not JSON (empty, HTML, plain text)
        body = response.text
    print(f"{mark} {method} {url} → {response.status_code} {body}")
    return response


# =============================================================================
# 2. Settings from the Environment ⚙️
# =============================================================================
# 🔰 BEGINNER: The same code runs on your laptop, in testing and in
# production, with different settings: database URL, allowed origins, log
# level. Keep them in environment variables (or a .env file), never in code.
# pydantic-settings reads them into a typed, validated object.
#
#   SHOP_ENVIRONMENT=production                       → settings.environment == "production"
#   SHOP_CORS_ORIGINS='["https://shop.example.com"]'  → a list
#
# ❌ BAD:  DEBUG = True; DB_PASSWORD = "hunter2"     # hard-coded, committed to git
# ✅ GOOD: class Settings(BaseSettings): ...; settings via a cached dependency
#
# 🎓 INTERMEDIATE: `env_prefix` avoids clashes with other programs' variables.
# A wrong value (SHOP_LOG_LEVEL=LOUD) fails at startup, not at 3 a.m. Wrap
# Settings in an @lru_cache dependency so it is built once and tests can
# override it. Add env_file=".env" to also read a dotenv file.


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SHOP_", extra="ignore")

    app_name: str = "Bookshop API"
    environment: Literal["development", "testing", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])
    page_size_max: int = Field(default=50, ge=1, le=500)


@lru_cache
def get_settings() -> Settings:
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings)]


def demo_settings() -> None:
    print("\n⚙️ 2. Settings from the Environment")
    print(f"✅ defaults: {Settings().model_dump()}")
    prod = Settings(environment="production", log_level="WARNING")  # as if from SHOP_* env vars
    print(f"✅ production: environment={prod.environment}, log_level={prod.log_level}")
    try:
        Settings(log_level="LOUD")
    except ValidationError as exc:
        print(f"❌ invalid value rejected: {exc.errors()[0]['msg']}")
    print("💡 In real life the values come from SHOP_* environment variables.")


# =============================================================================
# 3. Logging 📜
# =============================================================================
# 🔰 BEGINNER: In production nobody watches your terminal. Logs are how you
# find out what happened. Use the `logging` module (not print), one logger per
# module, and include a request ID so you can follow one request through.
#
# ❌ BAD:  print("got order", order)                 # no level, no time, may leak data
# ✅ GOOD: logger.info("order placed", extra={...})  # levelled, structured
#
# 🎓 INTERMEDIATE: JSON logs (one object per line) are easy for log
# platforms to search. Never log passwords, tokens or full card numbers.
# Uvicorn has its own loggers ("uvicorn.access", "uvicorn.error").


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {"level": record.levelname, "logger": record.name, "msg": record.getMessage()}
        entry.update(getattr(record, "fields", {}))
        return json.dumps(entry)


def configure_logging(level: str) -> logging.Logger:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    log = logging.getLogger("bookshop")
    log.handlers[:] = [handler]
    log.setLevel(level)
    log.propagate = False
    return log


logger = configure_logging("INFO")


async def log_requests(request: Request, call_next):
    request_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:12]
    start = time.perf_counter()
    response = await call_next(request)
    fields = {
        "request_id": request_id,
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "ms": round((time.perf_counter() - start) * 1000, 2),
    }
    logger.info("request", extra={"fields": fields})
    response.headers["X-Request-ID"] = request_id
    return response


# =============================================================================
# 4. Project Layout with APIRouter 🗂️
# =============================================================================
# 🔰 BEGINNER: One giant main.py gets hard to read. APIRouter is a "mini app"
# for one area (books, orders, admin). Each lives in its own file and main.py
# includes them, like chapters in a book.
#
#   app/
#   ├── main.py          → create_app(), include_router(...)
#   ├── settings.py      → Settings, get_settings
#   ├── db.py            → engine, get_session
#   └── routers/
#       ├── books.py     → router = APIRouter(prefix="/books", tags=["books"])
#       └── health.py
#
# 🎓 INTERMEDIATE: A router's `dependencies=[...]` apply to all its routes,
# e.g. an admin router that requires the admin role. Prefixes stack:
# include_router(books_router, prefix="/v1") → /v1/books/...

books_router = APIRouter(prefix="/books", tags=["books"])
BOOKS = [{"id": i, "title": f"Book {i}"} for i in range(1, 101)]


@books_router.get("")
def list_books(settings: SettingsDep, limit: int = 10):
    limit = min(limit, settings.page_size_max)
    return {"count": limit, "books": BOOKS[:limit]}


@books_router.get("/{book_id}")
def get_book(book_id: int):
    if not 1 <= book_id <= len(BOOKS):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return BOOKS[book_id - 1]


# =============================================================================
# 5. Health Checks 🩺
# =============================================================================
# 🔰 BEGINNER: Load balancers and Kubernetes ask your app "are you OK?" every
# few seconds. Two simple endpoints answer:
#
#   /health/live  → the process is running (restart me if this fails)
#   /health/ready → I can serve traffic: database reachable, caches loaded
#
# 🎓 INTERMEDIATE: Keep liveness trivial; if it checks the database, a DB
# outage restarts every pod and makes things worse. Readiness returns 503
# while not ready so traffic is routed elsewhere. include_in_schema=False
# keeps them out of /docs.

health_router = APIRouter(prefix="/health", tags=["health"])


@health_router.get("/live", include_in_schema=False)
def live():
    return {"status": "alive"}


@health_router.get("/ready", include_in_schema=False)
def ready(request: Request):
    if not getattr(request.app.state, "ready", False):
        return JSONResponse(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, content={"status": "starting"})
    return {"status": "ready"}


# =============================================================================
# 6. Versioning & the App Factory 🏭
# =============================================================================
# 🔰 BEGINNER: Put a version in the URL (/v1/books) so you can change the API
# later without breaking old clients. A `create_app(settings)` *factory*
# builds the app from settings, so tests can build one with test settings.
#
# 🎓 INTERMEDIATE: Hide /docs and /openapi.json in production if your API is
# private (docs_url=None, openapi_url=None). The lifespan marks the app ready
# after startup work and not-ready during shutdown.


def create_app(settings: Settings) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info("startup", extra={"fields": {"environment": settings.environment}})
        app.state.ready = True
        yield
        app.state.ready = False
        logger.info("shutdown")

    is_prod = settings.environment == "production"
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        lifespan=lifespan,
        docs_url=None if is_prod else "/docs",
        openapi_url=None if is_prod else "/openapi.json",
    )
    app.middleware("http")(log_requests)
    app.include_router(health_router)
    app.include_router(books_router, prefix="/v1")
    app.dependency_overrides[get_settings] = lambda: settings
    return app


def demo_routers_and_logging() -> None:
    print("\n🗂️ 3 + 4. Logging & Routers (each JSON log line is printed before its result)")
    app = create_app(Settings(page_size_max=3))
    with TestClient(app) as client:
        show(client, "GET", "/v1/books?limit=10")
        show(client, "GET", "/v1/books/2", headers={"X-Request-ID": "demo-42"})
        show(client, "GET", "/v1/books/500")
    print("💡 Router prefix /books + include prefix /v1 = /v1/books; settings capped the page at 3.")


def demo_health() -> None:
    print("\n🩺 5. Health Checks")
    app = create_app(Settings())
    show(TestClient(app), "GET", "/health/ready")  # no `with`: lifespan has not run
    with TestClient(app) as started:
        show(started, "GET", "/health/live")
        show(started, "GET", "/health/ready")
    print("💡 Not ready before startup (503), ready after it.")


def demo_factory() -> None:
    print("\n🏭 6. Versioning & the App Factory")
    for env in ("development", "production"):
        with TestClient(create_app(Settings(environment=env))) as client:
            print(f"   {env:<12} GET /docs → {client.get('/docs').status_code}")
    print("💡 Same code, different settings: docs are off in production.")


# =============================================================================
# 7. Deployment Notes 🚀
# =============================================================================
# 🔰 BEGINNER: To serve the app for real, run an ASGI server:
#
#     fastapi dev app/main.py                     # development, auto-reload
#     fastapi run app/main.py --workers 4         # production, no reload
#     uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4   # same, explicit
#
# A minimal Dockerfile:
#
#     FROM python:3.12-slim
#     WORKDIR /code
#     COPY requirements.txt .
#     RUN pip install --no-cache-dir -r requirements.txt
#     COPY app ./app
#     CMD ["fastapi", "run", "app/main.py", "--port", "80"]
#
# 🎓 INTERMEDIATE:
# - Workers: roughly one per CPU core. In Kubernetes, prefer one worker per
#   container and scale containers instead.
# - Behind a reverse proxy (nginx, a cloud load balancer) that terminates
#   HTTPS, pass `--proxy-headers` and `--forwarded-allow-ips` so URLs and
#   client IPs are correct.
# - Serverless (AWS Lambda) works with an ASGI adapter such as Mangum.
# - Run database migrations (Alembic) as a separate release step, not at
#   import time in every worker.


def demo_deployment() -> None:
    print("\n🚀 7. Deployment Notes")
    print("   development: fastapi dev app/main.py")
    print("   production:  fastapi run app/main.py --workers 4")
    print("💡 See the comments above for the Dockerfile and proxy settings.")


# =============================================================================
# 8. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                           | Use when                                        |
# |----------------------------------|-------------------------------------------------|
# | APIRouter per area               | More than a handful of routes                   |
# | pydantic-settings + env vars     | Any value that differs between environments     |
# | @lru_cache get_settings          | Build settings once; override in tests          |
# | JSON logs + request ID           | Logs go to a platform that searches them        |
# | /health/live + /health/ready     | Load balancers, Kubernetes probes               |
# | create_app(settings) factory     | Tests and multiple configurations               |
# | fastapi run --workers N          | A VM or bare container                          |
#
# ✅ Production checklist
# - Secrets only from the environment; nothing secret in git or logs.
# - HTTPS everywhere; exact CORS origins; TrustedHost configured.
# - Output models on every route; consistent error format; safe 500s.
# - Timeouts and connection pooling for databases and outbound HTTP.
# - Tests in CI (Lesson 10) and migrations as a release step.


# =============================================================================
# 9. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - pydantic-settings loads typed config from SHOP_* env vars
# - JSON logs with a request ID make production debuggable
# - APIRouter splits the app into modules with prefixes, tags and dependencies
# - Liveness and readiness endpoints keep load balancers informed
# - An app factory + lifespan make the app testable and deployable
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Add an `orders` router with prefix "/orders" and include it under /v1.
#   2. Add `maintenance: bool` to Settings and return 503 from /v1/books when it's true.
#   3. Change log_level to DEBUG and add a logger.debug line in get_book.
# 🎓 INTERMEDIATE:
#   1. Make /health/ready run `SELECT 1` against PostgreSQL (Lesson 09).
#   2. Add a /v2/books router whose response model renames `title` to `name`.
#   3. Split this file into the app/ layout shown in section 4 and run it with `fastapi dev`.
#
# 🎓 Course complete! Revisit the 🎓 INTERMEDIATE sections and build your own API.


def main() -> None:
    print("✅ Lesson 11 ready\n")
    demo_settings()
    demo_routers_and_logging()
    demo_health()
    demo_factory()
    demo_deployment()
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
