"""
# 🧪 Lesson 10: Background Tasks, Lifespan & Testing

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 10_background_tasks_lifespan_and_testing.py
Or:       pytest 10_background_tasks_lifespan_and_testing.py

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Run work after the response is sent with **BackgroundTasks**
2. Open and close shared resources with a **lifespan** handler and **app.state**
3. Use **TestClient as a context manager** so lifespan runs in tests
4. Write **pytest-style tests** with plain **assert**
5. Replace real services in tests with **app.dependency_overrides**
6. Share setup between tests with **pytest fixtures**

---

## 📖 Table of Contents
1. Setup & Helper
2. Background Tasks 📨
3. Lifespan: Startup & Shutdown 🔋
4. Testing with TestClient ✅
5. Overriding Dependencies in Tests 🔁
6. pytest Fixtures 🧰
7. Comparison & Best Practices
8. Summary & Exercises
"""

from collections.abc import Iterator
from contextlib import asynccontextmanager
from typing import Annotated

import httpx
import pytest
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Request, status
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

LIFECYCLE: list[str] = []  # what the lifespan did, so demos can print it
OUTBOX: list[str] = []  # stands in for an email server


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
# 3. Lifespan: Startup & Shutdown 🔋   (defined first: FastAPI() needs it)
# =============================================================================
# 🔰 BEGINNER: Some things should happen once when the app starts (load a
# price list, open a connection pool) and once when it stops (close them).
# A *lifespan* function does both: code before `yield` runs at startup, code
# after `yield` runs at shutdown. Like opening and closing a shop each day.
#
# ❌ BAD:  @app.on_event("startup") / @app.on_event("shutdown")   # deprecated
# ✅ GOOD: @asynccontextmanager async def lifespan(app): ...; FastAPI(lifespan=lifespan)
#
# 🎓 INTERMEDIATE: Store shared objects on `app.state`; endpoints reach them
# through `request.app.state`. Wrap them in a dependency so tests can swap
# them. Lifespan runs only when the server (or a `with TestClient(app)`
# block) starts, NOT on a bare TestClient(app).


class PriceList:
    def __init__(self) -> None:
        self.prices = {"mug": 8.5, "lamp": 24.0, "notebook": 3.0}
        self.closed = False

    def price(self, item: str) -> float:
        if item not in self.prices:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No price for {item!r}")
        return self.prices[item]


@asynccontextmanager
async def lifespan(app: FastAPI):
    LIFECYCLE.append("startup: price list loaded")
    app.state.price_list = PriceList()
    yield
    app.state.price_list.closed = True
    LIFECYCLE.append("shutdown: price list closed")


app = FastAPI(title="Lesson 10: Background Tasks, Lifespan & Testing", lifespan=lifespan)


def get_price_list(request: Request) -> PriceList:
    return request.app.state.price_list


PriceListDep = Annotated[PriceList, Depends(get_price_list)]


@app.get("/prices/{item}")
def get_price(item: str, price_list: PriceListDep):
    return {"item": item, "price": price_list.price(item)}


def demo_lifespan() -> None:
    print("\n🔋 3. Lifespan: Startup & Shutdown")
    LIFECYCLE.clear()
    with TestClient(app) as client:
        print(f"   after entering:  {LIFECYCLE}")
        show(client, "GET", "/prices/mug")
    print(f"   after leaving:   {LIFECYCLE}")
    print("💡 `with TestClient(app)` ran startup on entry and shutdown on exit.")


# =============================================================================
# 2. Background Tasks 📨
# =============================================================================
# 🔰 BEGINNER: Some work doesn't need to finish before you answer, like
# sending a "thanks for your order" email. Add it to BackgroundTasks and
# FastAPI runs it *after* the response has gone out, so the client doesn't
# wait. Like a waiter who brings your food first and tidies up afterwards.
#
# ❌ BAD:  send_email(...) inside the endpoint      # client waits for the mail server
# ✅ GOOD: background_tasks.add_task(send_email, ...)
#
# 🎓 INTERMEDIATE: Background tasks run in the same process. If the server
# restarts, queued tasks are lost, and failures are only logged. For
# important or slow jobs use a real queue (Celery, RQ, arq, a cloud queue).
# Dependencies can add tasks too.


class Order(BaseModel):
    email: str
    item: str
    quantity: int = Field(ge=1)


def send_confirmation(email: str, message: str) -> None:
    OUTBOX.append(f"to={email}: {message}")


@app.post("/orders", status_code=status.HTTP_201_CREATED)
def place_order(order: Order, background_tasks: BackgroundTasks, price_list: PriceListDep):
    total = price_list.price(order.item) * order.quantity
    background_tasks.add_task(send_confirmation, order.email, f"{order.quantity} x {order.item} = {total}")
    return {"status": "accepted", "total": total}


def demo_background_tasks() -> None:
    print("\n📨 2. Background Tasks")
    OUTBOX.clear()
    with TestClient(app) as client:
        show(client, "POST", "/orders", json={"email": "ada@example.com", "item": "lamp", "quantity": 2})
    print(f"   outbox: {OUTBOX}")
    print("💡 The email was sent after the 201 response was built.")


# =============================================================================
# 4. Testing with TestClient ✅
# =============================================================================
# 🔰 BEGINNER: A test is a small function that calls your API and *asserts*
# what should be true. pytest finds every function named `test_*` and runs
# it; a failing assert shows exactly which values differed.
#
#   def test_something():
#       response = client.get("/url")
#       assert response.status_code == 200
#       assert response.json() == {...}
#
# 🎓 INTERMEDIATE: Test behaviour through HTTP (status, body, headers), not
# internals. That way you can refactor freely. Test the unhappy paths too:
# 404s, 422s, permissions.


def test_price_found() -> None:
    with TestClient(app) as client:
        response = client.get("/prices/mug")
    assert response.status_code == 200
    assert response.json() == {"item": "mug", "price": 8.5}


def test_price_missing_is_404() -> None:
    with TestClient(app) as client:
        response = client.get("/prices/sofa")
    assert response.status_code == 404
    assert "sofa" in response.json()["detail"]


def test_order_validation() -> None:
    with TestClient(app) as client:
        response = client.post("/orders", json={"email": "a@b.co", "item": "mug", "quantity": 0})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "quantity"]


# =============================================================================
# 5. Overriding Dependencies in Tests 🔁
# =============================================================================
# 🔰 BEGINNER: Tests shouldn't send real emails or call a real payment
# service. Because the endpoint *asks* for the price list through
# `get_price_list`, a test can hand it a fake instead:
#
#   app.dependency_overrides[get_price_list] = lambda: FakePriceList()
#
# 🎓 INTERMEDIATE: Always clear overrides when the test ends (a fixture with
# yield does this reliably, see section 6). Overrides work for any
# dependency: sessions, current user, settings.


class FakePriceList(PriceList):
    def __init__(self) -> None:
        super().__init__()
        self.prices = {"mug": 1.0}


def test_order_with_fake_prices() -> None:
    app.dependency_overrides[get_price_list] = FakePriceList
    try:
        with TestClient(app) as client:
            response = client.post("/orders", json={"email": "t@example.com", "item": "mug", "quantity": 3})
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 201
    assert response.json()["total"] == 3.0


# =============================================================================
# 6. pytest Fixtures 🧰
# =============================================================================
# 🔰 BEGINNER: A fixture is shared setup that pytest passes into any test
# that names it as a parameter. Code after `yield` is the cleanup. Here the
# `client` fixture starts the app (lifespan included), installs the fake
# price list, and clears the override afterwards.
#
# 🎓 INTERMEDIATE: Put fixtures in conftest.py so every test file can use
# them. Scope them (`scope="module"`) when setup is expensive, e.g. creating
# a test database schema once per file.


@pytest.fixture
def client() -> Iterator[TestClient]:
    app.dependency_overrides[get_price_list] = FakePriceList
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_fixture_client_uses_fake(client: TestClient) -> None:
    assert client.get("/prices/mug").json()["price"] == 1.0
    assert client.get("/prices/lamp").status_code == 404


def test_background_task_queued(client: TestClient) -> None:
    OUTBOX.clear()
    client.post("/orders", json={"email": "f@example.com", "item": "mug", "quantity": 2})
    assert OUTBOX == ["to=f@example.com: 2 x mug = 2.0"]


def run_tests() -> None:
    """A tiny stand-in for pytest so `python` can run the tests too."""
    print("\n✅ 4-6. Running the tests")
    plain = [test_price_found, test_price_missing_is_404, test_order_validation, test_order_with_fake_prices]
    for test in plain:
        test()
        print(f"   PASSED {test.__name__}")
    for test in (test_fixture_client_uses_fake, test_background_task_queued):
        fixture = client.__wrapped__()  # pytest normally does this for us
        test(next(fixture))
        next(fixture, None)  # run the fixture's cleanup
        print(f"   PASSED {test.__name__}")
    print("💡 Run `pytest 10_background_tasks_lifespan_and_testing.py -v` for the real thing.")


# =============================================================================
# 7. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                         | Use when                                            |
# |--------------------------------|-----------------------------------------------------|
# | BackgroundTasks                | Small, quick follow-up work (emails, cache warm-up) |
# | Task queue (Celery/RQ/arq)     | Slow, retryable or must-not-lose jobs               |
# | lifespan + app.state           | Resources shared by all requests (pools, clients)   |
# | with TestClient(app)           | Tests that need startup/shutdown to run             |
# | dependency_overrides           | Swap databases, users, external services in tests   |
# | pytest fixture with yield      | Shared setup + guaranteed cleanup                   |
#
# ✅ Best practices
# - Never use @app.on_event; use lifespan.
# - Reach shared resources through dependencies so tests can override them.
# - One behaviour per test, named after what it proves.
# - Test error paths, not just the happy path.


# =============================================================================
# 8. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - BackgroundTasks run after the response is sent
# - lifespan sets up and tears down shared resources; app.state holds them
# - `with TestClient(app)` triggers lifespan
# - Tests are functions with asserts; pytest finds test_* functions
# - dependency_overrides + fixtures give isolated, repeatable tests
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Write test_order_total that checks 2 lamps cost 48.0 with the real price list.
#   2. Add a second background task that appends to an AUDIT list; test it.
#   3. Make a test fail on purpose and read pytest's output.
# 🎓 INTERMEDIATE:
#   1. Use @pytest.mark.parametrize to test several items and prices in one test.
#   2. Create a Postgres session in lifespan (Lesson 09) and override it in tests
#      with a session bound to a separate schema.
#   3. Use httpx.AsyncClient with ASGITransport to write an async test.
#
# 📚 Next: Lesson 11 - Production & Best Practices!


def main() -> None:
    print("✅ Lesson 10 ready\n")
    demo_background_tasks()
    demo_lifespan()
    run_tests()
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
