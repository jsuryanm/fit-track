"""
# 🚀 Lesson 01: Introduction & Fundamentals

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 01_introduction_and_fundamentals.py

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Explain what an **API** and a **path operation** are
2. Create a **FastAPI app** and register routes with **decorators**
3. Use the main **HTTP methods** (GET, POST, PUT, DELETE) for the right job
4. Know what a handler may **return** and how it becomes JSON
5. Choose between **def** and **async def**
6. Call your API with **TestClient** and read the auto-generated **OpenAPI docs**

---

## 📖 Table of Contents
1. Setup & Helper
2. What Is an API? 🌐
3. Your First Route 👋
4. HTTP Methods 🔁
5. What Can a Handler Return? 📤
6. def vs async def ⚡
7. Automatic Docs & OpenAPI 📘
8. Comparison & Best Practices
9. Summary & Exercises
"""

import asyncio
from datetime import date

import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI(
    title="Lesson 01: Introduction & Fundamentals",
    description="A tiny bookshop API used to learn the basics.",
    version="1.0.0",
)

# A tiny in-memory "database" of books. Real storage arrives in Lesson 09.
BOOKS: dict[int, dict] = {
    1: {"id": 1, "title": "The Hobbit", "author": "J. R. R. Tolkien"},
    2: {"id": 2, "title": "Dune", "author": "Frank Herbert"},
}


# =============================================================================
# 1. Setup & Helper
# =============================================================================
# 🔰 BEGINNER: TestClient lets us call the API like a browser would, without
# starting a server. `show` prints each request and what came back, so every
# demo below is just a list of calls to read.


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
# 2. What Is an API? 🌐
# =============================================================================
# 🔰 BEGINNER: An API is a restaurant menu for programs. The client (a browser,
# a phone app, another server) orders by sending an HTTP request to a URL, and
# the kitchen (your code) sends back a response, usually JSON.
#
#   request:  GET /books/1                  → "which dish, from which page"
#   response: 200 {"id": 1, "title": ...}   → "here is your dish"
#
# FastAPI is the waiter: it reads the request, calls the right Python function
# (a *path operation*), and turns what you return into a JSON response.
#
# 🎓 INTERMEDIATE: FastAPI = Starlette (the ASGI web toolkit: routing,
# requests, responses) + Pydantic (validation and serialisation) + OpenAPI
# generation. An ASGI server such as uvicorn speaks HTTP and calls `app`.


@app.get("/")
def root():
    return {"message": "Welcome to the bookshop API"}


def demo_what_is_an_api(client: TestClient) -> None:
    print("\n🌐 2. What Is an API?")
    response = show(client, "GET", "/")
    print(f"💡 Content-Type was {response.headers['content-type']!r}: the dict became JSON.")


# =============================================================================
# 3. Your First Route 👋
# =============================================================================
# 🔰 BEGINNER: A route is "this URL + this method → this function". The
# decorator `@app.get("/hello/{name}")` registers the function underneath it.
# A part in curly braces is a *path parameter* (Lesson 02 goes deeper).
#
# ❌ BAD:  one function that checks request.url itself and branches by hand
# ✅ GOOD: one small decorated function per route
#
# 🎓 INTERMEDIATE: The decorator does not wrap or change your function; it
# stores it in `app.router.routes`. You can still call `hello("Ada")` directly
# in plain Python, which makes handlers easy to unit-test.


@app.get("/hello/{name}")
def hello(name: str):
    return {"greeting": f"Hello, {name}!"}


def demo_first_route(client: TestClient) -> None:
    print("\n👋 3. Your First Route")
    show(client, "GET", "/hello/Ada")
    show(client, "GET", "/nowhere")
    print(f"💡 Direct call, no HTTP at all: {hello('Grace')}")
    print("💡 An unknown URL gives 404 for free.")


# =============================================================================
# 4. HTTP Methods 🔁
# =============================================================================
# 🔰 BEGINNER: The method says what you want to *do* with a URL:
#
#   GET    → read            (safe, change nothing)
#   POST   → create          (send new data)
#   PUT    → replace/update
#   DELETE → remove
#
# The same URL can do different things for different methods.
#
# ❌ BAD:  GET /delete_book?id=2      # a link preview or crawler could delete data
# ✅ GOOD: DELETE /books/2
#
# 🎓 INTERMEDIATE: GET, PUT and DELETE should be *idempotent* (repeating them
# leaves the same state); POST usually is not. Calling a method a route does
# not support gives 405 Method Not Allowed, not 404.


@app.get("/books")
def list_books():
    return list(BOOKS.values())


@app.post("/books")
def create_book(title: str, author: str):  # query params for now; bodies come in Lesson 03
    new_id = max(BOOKS, default=0) + 1
    BOOKS[new_id] = {"id": new_id, "title": title, "author": author}
    return BOOKS[new_id]


@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    removed = BOOKS.pop(book_id, None)
    return {"deleted": removed is not None}


def demo_http_methods(client: TestClient) -> None:
    print("\n🔁 4. HTTP Methods")
    show(client, "GET", "/books")
    show(client, "POST", "/books?title=Emma&author=Jane Austen")
    show(client, "DELETE", "/books/2")
    show(client, "GET", "/books")
    show(client, "PUT", "/books/1")
    print("💡 Same URL /books, different methods; PUT has no route → 405.")


# =============================================================================
# 5. What Can a Handler Return? 📤
# =============================================================================
# 🔰 BEGINNER: Return ordinary Python values and FastAPI converts them:
# dicts and lists become JSON objects and arrays, numbers and strings stay as
# they are, `None` becomes `null`, and dates become ISO strings.
#
# ❌ BAD:  return json.dumps({"a": 1})    # a JSON *string* inside JSON: "{\"a\": 1}"
# ✅ GOOD: return {"a": 1}
#
# 🎓 INTERMEDIATE: Return values go through `jsonable_encoder`, which knows
# datetimes, UUIDs, Decimals, Enums and Pydantic models. Lesson 04 shows how a
# `response_model` filters and documents the output.


@app.get("/types/dict")
def return_dict():
    return {"title": "Dune", "in_stock": True, "rating": 4.5, "sequel": None}


@app.get("/types/list")
def return_list():
    return ["fiction", "poetry", "history"]


@app.get("/types/date")
def return_date():
    return {"published": date(1965, 8, 1)}


def demo_return_values(client: TestClient) -> None:
    print("\n📤 5. What Can a Handler Return?")
    show(client, "GET", "/types/dict")
    show(client, "GET", "/types/list")
    show(client, "GET", "/types/date")
    print("💡 True → true, None → null, date → '1965-08-01'.")


# =============================================================================
# 6. def vs async def ⚡
# =============================================================================
# 🔰 BEGINNER: Both work. Use `async def` when your code *awaits* something
# (an async database driver, httpx.AsyncClient, asyncio.sleep). Use plain
# `def` for normal blocking code: FastAPI runs it in a thread pool so it does
# not freeze the server.
#
# ❌ BAD:  async def handler(): time.sleep(2)          # blocks the event loop for everyone
# ✅ GOOD: async def handler(): await asyncio.sleep(2)  # or a plain def with time.sleep
#
# 🎓 INTERMEDIATE: An `async def` handler runs on the event loop itself. One
# blocking call inside it stalls every concurrent request. When unsure, plain
# `def` is the safe default.


@app.get("/slow/sync")
def slow_sync():
    return {"style": "def", "runs_in": "thread pool"}


@app.get("/slow/async")
async def slow_async():
    await asyncio.sleep(0.01)  # stands in for awaiting a network call
    return {"style": "async def", "runs_in": "event loop"}


def demo_sync_vs_async(client: TestClient) -> None:
    print("\n⚡ 6. def vs async def")
    show(client, "GET", "/slow/sync")
    show(client, "GET", "/slow/async")
    print("💡 The client cannot tell the difference; only the server's scheduling changes.")


# =============================================================================
# 7. Automatic Docs & OpenAPI 📘
# =============================================================================
# 🔰 BEGINNER: FastAPI writes a machine-readable description of your API,
# the OpenAPI schema, at /openapi.json. Two web pages are built from it:
#
#   /docs   → Swagger UI: click a route, "Try it out", send real requests
#   /redoc  → ReDoc: clean read-only reference
#
# Run a real server and open http://127.0.0.1:8000/docs :
#
#     fastapi dev 01_introduction_and_fundamentals.py      # auto-reload while coding
#     uvicorn 01_introduction_and_fundamentals:app --reload # older equivalent
#
# 🎓 INTERMEDIATE: Docstrings, `summary=`, `tags=` and type hints all flow
# into the schema. Clients can be generated from /openapi.json. Turn the
# pages off in production with FastAPI(docs_url=None, redoc_url=None) if needed.


@app.get("/books/count", tags=["books"], summary="How many books we have")
def count_books():
    """Returns the number of books currently in the shop."""
    return {"count": len(BOOKS)}


def demo_docs(client: TestClient) -> None:
    print("\n📘 7. Automatic Docs & OpenAPI")
    schema = client.get("/openapi.json").json()
    print(f"✅ OpenAPI {schema['openapi']} for {schema['info']['title']!r} v{schema['info']['version']}")
    for path, ops in schema["paths"].items():
        print(f"   {', '.join(m.upper() for m in ops):<12} {path}")
    docs = client.get("/docs")
    print(f"✅ GET /docs → {docs.status_code} ({docs.headers['content-type']}, Swagger UI page)")
    print(f"💡 Summary from the decorator: {schema['paths']['/books/count']['get']['summary']!r}")


# =============================================================================
# 8. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                        | Use when                                          |
# |-------------------------------|---------------------------------------------------|
# | @app.get                      | Reading data, never changes state                 |
# | @app.post                     | Creating something new                            |
# | @app.put / @app.patch         | Replacing / partially updating                    |
# | @app.delete                   | Removing                                          |
# | def handler                   | Blocking code (most libraries, sync DB drivers)   |
# | async def handler             | You await async libraries                         |
# | TestClient                    | Calling the app in tests and scripts, no server   |
# | fastapi dev / uvicorn         | Serving the app for real HTTP clients             |
#
# ✅ Best practices
# - Use nouns in URLs (/books) and let the method be the verb.
# - Return plain Python data; let FastAPI serialise it.
# - Never block inside `async def`.
# - Add `title`, `version` and `tags` early: they make /docs useful.


# =============================================================================
# 9. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - An API maps (method, URL) to a function: a path operation
# - FastAPI turns return values into JSON and builds OpenAPI docs for free
# - GET/POST/PUT/DELETE each have a job; wrong method → 405, wrong URL → 404
# - def runs in a thread pool, async def on the event loop
# - TestClient calls the app without a server
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Add GET /books/{book_id} that returns one book (or {"error": ...} when missing).
#   2. Add a `tags=["books"]` argument to every /books route and look at /docs.
#   3. Return a set from a route. What does the JSON look like?
# 🎓 INTERMEDIATE:
#   1. Add PUT /books/{book_id} that replaces the title; is it idempotent?
#   2. Time 10 concurrent calls to an `async def` route that calls time.sleep(0.1).
#      Then switch it to `def`. Explain the difference.
#   3. Serve this file with `fastapi dev` and generate a client from /openapi.json.
#
# 📚 Next: Lesson 02 - Path & Query Parameters!


def main() -> None:
    client = TestClient(app)
    print("✅ Lesson 01 ready\n")
    demo_what_is_an_api(client)
    demo_first_route(client)
    demo_http_methods(client)
    demo_return_values(client)
    demo_sync_vs_async(client)
    demo_docs(client)
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
