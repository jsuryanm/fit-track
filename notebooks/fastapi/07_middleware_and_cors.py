"""
# 🧅 Lesson 07: Middleware & CORS

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 07_middleware_and_cors.py

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Explain what **middleware** is and where it sits around every request
2. Write an **@app.middleware("http")** function with **call_next**
3. Add a **request ID** and share data through **request.state**
4. Predict **middleware order** (last added = outermost)
5. Use built-in middleware: **GZipMiddleware** and **TrustedHostMiddleware**
6. Let browsers on other sites call your API with **CORSMiddleware** and **preflight** requests

---

## 📖 Table of Contents
1. Setup & Helper
2. Your First Middleware ⏱️
3. Request IDs & request.state 🏷️
4. Middleware Order 🧅
5. Built-in Middleware: GZip & Trusted Hosts 🗜️
6. CORS: Letting Browsers In 🌍
7. Comparison & Best Practices
8. Summary & Exercises
"""

import time
import uuid

import httpx
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.testclient import TestClient

app = FastAPI(title="Lesson 07: Middleware & CORS")
ORDER_LOG: list[str] = []  # middlewares write here so section 4 can print the order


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


@app.get("/books")
def list_books(request: Request):
    ORDER_LOG.append("route")
    return {"books": ["Dune", "Emma"], "request_id": getattr(request.state, "request_id", None)}


@app.get("/catalogue")
def big_catalogue():
    return {"books": [f"Book number {i}" for i in range(300)]}


# =============================================================================
# 2. Your First Middleware ⏱️
# =============================================================================
# 🔰 BEGINNER: Middleware is code that wraps *every* request, like the
# security gate at an airport: everyone passes through it on the way in and
# on the way out. It gets the request, calls `call_next(request)` to run the
# rest of the app, and can then change the response.
#
#   before call_next → runs on the way in (start a timer)
#   after  call_next → runs on the way out (add a header)
#
# ❌ BAD:  start = time.perf_counter() copied into every endpoint
# ✅ GOOD: one timing middleware for the whole app
#
# 🎓 INTERMEDIATE: `@app.middleware("http")` is a thin wrapper over
# Starlette's BaseHTTPMiddleware. For heavy streaming, pure ASGI middleware is
# faster; for adding headers and logging, this form is fine.


@app.middleware("http")
async def add_process_time(request: Request, call_next):
    ORDER_LOG.append("timing: in")
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time-ms"] = f"{(time.perf_counter() - start) * 1000:.2f}"
    ORDER_LOG.append("timing: out")
    return response


def demo_first_middleware(client: TestClient) -> None:
    print("\n⏱️ 2. Your First Middleware")
    response = show(client, "GET", "/books")
    print(f"   X-Process-Time-ms: {response.headers['x-process-time-ms']}")
    print("💡 The endpoint never mentioned timing; the middleware added the header.")


# =============================================================================
# 3. Request IDs & request.state 🏷️
# =============================================================================
# 🔰 BEGINNER: Giving each request a unique ID is like a parcel tracking
# number: logs, errors and the client's response all carry it, so you can
# find one request among thousands. Reuse the client's X-Request-ID if it
# sent one, otherwise make a new one.
#
# `request.state` is a scratch-pad that lives for one request. Middleware can
# write to it, and endpoints and dependencies can read it.
#
# 🎓 INTERMEDIATE: Only trust incoming IDs from your own proxies; validate
# length and characters so nobody injects junk into your logs.


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    ORDER_LOG.append("request-id: in")
    incoming = request.headers.get("x-request-id", "")
    request_id = incoming if incoming.isalnum() and len(incoming) <= 64 else uuid.uuid4().hex
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    ORDER_LOG.append("request-id: out")
    return response


def demo_request_ids(client: TestClient) -> None:
    print("\n🏷️ 3. Request IDs & request.state")
    response = show(client, "GET", "/books")
    print(f"   X-Request-ID (generated): {response.headers['x-request-id']}")
    response = show(client, "GET", "/books", headers={"X-Request-ID": "abc123"})
    print(f"   X-Request-ID (reused):    {response.headers['x-request-id']}")


# =============================================================================
# 4. Middleware Order 🧅
# =============================================================================
# 🔰 BEGINNER: Middlewares stack like onion layers. Each new one wraps the
# ones added before it, so the LAST one added is the OUTERMOST layer: it runs
# first on the way in and last on the way out.
#
#   added: timing, then request-id
#   in:    request-id → timing → route
#   out:   route → timing → request-id
#
# 🎓 INTERMEDIATE: Order matters in practice: CORS should be outermost so
# even error responses get CORS headers; GZip should wrap anything that
# produces large bodies.


def demo_order(client: TestClient) -> None:
    print("\n🧅 4. Middleware Order")
    ORDER_LOG.clear()
    client.get("/books")
    print("   " + " → ".join(ORDER_LOG))
    print("💡 request-id was added last, so it is the outermost layer.")


# =============================================================================
# 5. Built-in Middleware: GZip & Trusted Hosts 🗜️
# =============================================================================
# 🔰 BEGINNER: Some middleware is ready-made:
#
#   GZipMiddleware        → compresses big responses if the client accepts gzip
#   TrustedHostMiddleware → rejects requests whose Host header isn't yours (400)
#   HTTPSRedirectMiddleware → sends http:// requests to https://
#
# 🎓 INTERMEDIATE: GZip only pays off above `minimum_size` bytes; tiny bodies
# get bigger. In production a reverse proxy (nginx, a CDN) often does both
# jobs instead. TestClient sends Host "testserver", so we allow it here.

app.add_middleware(GZipMiddleware, minimum_size=500)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["testserver", "api.example.com"])


def demo_builtin(client: TestClient) -> None:
    print("\n🗜️ 5. Built-in Middleware: GZip & Trusted Hosts")
    response = client.get("/catalogue", headers={"Accept-Encoding": "gzip"})
    print(f"✅ /catalogue content-encoding = {response.headers.get('content-encoding')}")
    response = client.get("/catalogue", headers={"Accept-Encoding": "identity"})
    print(f"✅ /catalogue content-encoding = {response.headers.get('content-encoding')} (no gzip asked)")
    show(client, "GET", "/books", headers={"Host": "attacker.example.org"})
    print("💡 httpx un-zips for us; the wrong Host header was refused with 400.")


# =============================================================================
# 6. CORS: Letting Browsers In 🌍
# =============================================================================
# 🔰 BEGINNER: Browsers protect users with the *same-origin policy*: a page
# from https://shop.example.com may not read responses from another origin
# (e.g. https://api.example.com) unless that API says it's allowed. CORS
# (Cross-Origin Resource Sharing) is how the API says so, using
# Access-Control-Allow-* headers.
#
# For "non-simple" requests (PUT/DELETE, JSON bodies, custom headers) the
# browser first sends an OPTIONS *preflight* to ask permission.
#
# ❌ BAD:  allow_origins=["*"] together with allow_credentials=True  # not allowed, and unsafe
# ✅ GOOD: allow_origins=["https://shop.example.com"], only the methods/headers you need
#
# 🎓 INTERMEDIATE: CORS is enforced by *browsers* only. curl, servers and
# TestClient ignore it, so it is not an authentication mechanism. We add CORS
# last, so it is outermost and even errors from inner layers get CORS headers.

ALLOWED_ORIGINS = ["https://shop.example.com", "http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    expose_headers=["X-Request-ID", "X-Process-Time-ms"],
    max_age=600,
)


def demo_cors(client: TestClient) -> None:
    print("\n🌍 6. CORS: Letting Browsers In")
    good = client.get("/books", headers={"Origin": "https://shop.example.com"})
    print(f"✅ allowed origin → allow-origin = {good.headers.get('access-control-allow-origin')}")
    bad = client.get("/books", headers={"Origin": "https://evil.example.net"})
    print(f"❌ unknown origin → allow-origin = {bad.headers.get('access-control-allow-origin')}")
    preflight = client.options(
        "/books",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "DELETE",
            "Access-Control-Request-Headers": "Authorization",
        },
    )
    print(
        f"✅ preflight → {preflight.status_code}, methods = "
        f"{preflight.headers.get('access-control-allow-methods')}"
    )
    print("💡 No allow-origin header for the unknown site, so a browser would block it.")


# =============================================================================
# 7. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                         | Use when                                            |
# |--------------------------------|-----------------------------------------------------|
# | @app.middleware("http")        | Small cross-cutting logic: headers, timing, logging |
# | A dependency                   | Logic only some routes need, or that needs params   |
# | CORSMiddleware                 | A browser app on another origin calls your API      |
# | GZipMiddleware                 | Large JSON responses, no proxy compressing for you  |
# | TrustedHostMiddleware          | Defence against Host-header attacks                 |
# | Pure ASGI middleware           | Streaming / high-throughput paths                   |
#
# ✅ Best practices
# - List exact CORS origins per environment (from settings, Lesson 11).
# - Keep middleware fast: it runs on every request, including /health.
# - Add CORS last so it is outermost.
# - Return the request ID in responses and include it in every log line.


# =============================================================================
# 8. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - Middleware wraps every request: code before and after call_next
# - request.state carries per-request data like a request ID
# - Last added = outermost layer
# - CORS headers tell browsers which origins may call you; preflight asks first
# - GZip and TrustedHost come ready-made
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Add a middleware that sets `X-Powered-By: bookshop`.
#   2. Allow PUT in CORS and re-run the preflight with PUT.
#   3. Send a preflight from "https://evil.example.net" and look at the status.
# 🎓 INTERMEDIATE:
#   1. Write a middleware that returns 503 for every path except /health when a
#      MAINTENANCE flag is True (return a JSONResponse without calling call_next).
#   2. Use allow_origin_regex to allow every *.example.com subdomain.
#   3. Rewrite add_process_time as a pure ASGI middleware class.
#
# 📚 Next: Lesson 08 - Authentication with OAuth2 & JWT!


def main() -> None:
    client = TestClient(app)
    print("✅ Lesson 07 ready\n")
    demo_first_middleware(client)
    demo_request_ids(client)
    demo_order(client)
    demo_builtin(client)
    demo_cors(client)
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
