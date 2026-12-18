"""
# 🔌 Lesson 05: Dependencies

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 05_dependencies.py

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Share logic between endpoints with **Depends()** and **Annotated**
2. Use **classes as dependencies** for reusable parameter groups
3. Chain **sub-dependencies** and know that results are **cached per request**
4. Run setup and teardown code with **yield dependencies**
5. Attach checks to routes or the whole app with **dependencies=[...]**
6. Swap a dependency in tests with **app.dependency_overrides**

---

## 📖 Table of Contents
1. Setup & Helper
2. Your First Dependency 🔌
3. Classes as Dependencies 🏷️
4. Sub-dependencies & Caching 🪜
5. yield Dependencies: Setup & Teardown ♻️
6. Route-level & App-wide Dependencies 🚧
7. Overriding Dependencies 🔁
8. Comparison & Best Practices
9. Summary & Exercises
"""

from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException, Query, status
from fastapi.testclient import TestClient

EVENTS: list[str] = []  # records what dependencies did, so demos can print it


def count_request() -> None:
    EVENTS.append("app-wide dependency ran")


# App-wide dependency: runs before every route in this app.
app = FastAPI(title="Lesson 05: Dependencies", dependencies=[Depends(count_request)])

PRODUCTS = [{"id": i, "name": f"Product {i}", "price": i * 2.5} for i in range(1, 21)]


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
# 2. Your First Dependency 🔌
# =============================================================================
# 🔰 BEGINNER: A dependency is a function FastAPI calls *for* you before your
# endpoint, passing its result in. Think of it as a kitchen assistant who
# preps the ingredients so every cook gets them the same way.
#
# A dependency can take path/query/header parameters itself, exactly like an
# endpoint, and FastAPI validates them.
#
# ❌ BAD:  copy `skip: int = 0, limit: int = 10` + clamping into every list endpoint
# ❌ BAD:  def list_products(page: dict = Depends(pagination))   # older default-value style
# ✅ GOOD: Pagination = Annotated[dict, Depends(pagination)], then `page: Pagination`
#
# 🎓 INTERMEDIATE: The Annotated form is the documented style: the type alias
# is reusable, and the function stays callable as plain Python. Its
# parameters appear in /docs on every route that uses it.


def pagination(skip: Annotated[int, Query(ge=0)] = 0, limit: Annotated[int, Query(ge=1, le=50)] = 5) -> dict:
    return {"skip": skip, "limit": limit}


Pagination = Annotated[dict, Depends(pagination)]


@app.get("/products")
def list_products(page: Pagination):
    rows = PRODUCTS[page["skip"] : page["skip"] + page["limit"]]
    return {"page": page, "names": [p["name"] for p in rows]}


@app.get("/reviews")
def list_reviews(page: Pagination):
    return {"page": page, "reviews": []}


def demo_first_dependency(client: TestClient) -> None:
    print("\n🔌 2. Your First Dependency")
    show(client, "GET", "/products")
    show(client, "GET", "/products?skip=10&limit=3")
    show(client, "GET", "/reviews?limit=99")
    print("💡 Both endpoints share the same paging rules, written once.")


# =============================================================================
# 3. Classes as Dependencies 🏷️
# =============================================================================
# 🔰 BEGINNER: Any callable works with Depends, including a class. FastAPI
# reads the `__init__` parameters as query parameters and hands you an
# instance, so you get attribute access and autocompletion.
#
# 🎓 INTERMEDIATE: `Annotated[ProductFilter, Depends()]` with an empty Depends
# means "call the type itself". A *callable instance* (an object with
# `__call__`) lets you configure a dependency, e.g. PriceCap(10.0).


class ProductFilter:
    def __init__(self, q: str | None = None, max_price: float | None = None):
        self.q = q
        self.max_price = max_price

    def apply(self, rows: list[dict]) -> list[dict]:
        if self.q:
            rows = [r for r in rows if self.q in r["name"]]
        if self.max_price is not None:
            rows = [r for r in rows if r["price"] <= self.max_price]
        return rows


class PriceCap:
    def __init__(self, cap: float):
        self.cap = cap

    def __call__(self, max_price: float = 1000.0) -> float:
        return min(max_price, self.cap)


@app.get("/search")
def search(filters: Annotated[ProductFilter, Depends()]):
    return {"names": [r["name"] for r in filters.apply(PRODUCTS)]}


@app.get("/budget-search")
def budget_search(max_price: Annotated[float, Depends(PriceCap(10.0))]):
    return {"effective_max_price": max_price}


def demo_class_dependencies(client: TestClient) -> None:
    print("\n🏷️ 3. Classes as Dependencies")
    show(client, "GET", "/search?q=1&max_price=30")
    show(client, "GET", "/budget-search?max_price=500")
    print("💡 PriceCap(10.0) is a configured dependency: 500 was capped to 10.")


# =============================================================================
# 4. Sub-dependencies & Caching 🪜
# =============================================================================
# 🔰 BEGINNER: Dependencies can depend on other dependencies, forming a
# chain. FastAPI resolves the whole tree for you.
#
#   get_current_user  ← needs get_token  ← reads the Authorization header
#
# 🎓 INTERMEDIATE: Within ONE request, each dependency runs at most once and
# its result is shared, even if several other dependencies need it. Pass
# `Depends(dep, use_cache=False)` when you really want a fresh call.

USERS = {"token-ada": {"name": "Ada", "role": "admin"}, "token-bob": {"name": "Bob", "role": "customer"}}


def get_token(authorization: Annotated[str | None, Header()] = None) -> str:
    EVENTS.append("get_token ran")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")
    return authorization.removeprefix("Bearer ")


def get_current_user(token: Annotated[str, Depends(get_token)]) -> dict:
    if token not in USERS:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unknown token")
    return USERS[token]


def get_greeting(token: Annotated[str, Depends(get_token)]) -> str:
    return f"token ends with {token[-3:]}"


CurrentUser = Annotated[dict, Depends(get_current_user)]


@app.get("/me")
def read_me(user: CurrentUser, greeting: Annotated[str, Depends(get_greeting)]):
    return {"user": user, "greeting": greeting}


def demo_sub_dependencies(client: TestClient) -> None:
    print("\n🪜 4. Sub-dependencies & Caching")
    EVENTS.clear()
    show(client, "GET", "/me", headers={"Authorization": "Bearer token-ada"})
    print(f"   events: {EVENTS}")
    show(client, "GET", "/me")
    print("💡 get_token was needed twice but ran once; a missing header stopped the chain with 401.")


# =============================================================================
# 5. yield Dependencies: Setup & Teardown ♻️
# =============================================================================
# 🔰 BEGINNER: Some resources must be opened before the endpoint and closed
# after it: a database session, a file, a lock. Write the dependency with
# `yield`: code before yield is setup, the yielded value goes to the endpoint,
# code after yield is teardown. Like borrowing a library book and returning it.
#
# ❌ BAD:  session = open_session() inside every endpoint, and forgetting close()
# ✅ GOOD: def get_session(): s = open(); try: yield s; finally: s.close()
#
# 🎓 INTERMEDIATE: Wrap the yield in try/finally so teardown runs even when
# the endpoint raises. Exceptions are re-raised at the yield, so you can roll
# back on error; re-raise them so FastAPI still sends the right response.
# Lesson 09 uses exactly this for SQLAlchemy sessions.


class FakeSession:
    def __init__(self) -> None:
        self.closed = False


def get_session():
    session = FakeSession()
    EVENTS.append("session opened")
    try:
        yield session
        EVENTS.append("session committed")
    except HTTPException:
        EVENTS.append("session rolled back")
        raise
    finally:
        session.closed = True
        EVENTS.append("session closed")


@app.get("/orders/{order_id}")
def get_order(order_id: int, session: Annotated[FakeSession, Depends(get_session)]):
    EVENTS.append(f"endpoint used session (closed={session.closed})")
    if order_id > 100:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return {"order_id": order_id}


def demo_yield_dependencies(client: TestClient) -> None:
    print("\n♻️ 5. yield Dependencies: Setup & Teardown")
    for url in ("/orders/7", "/orders/999"):
        EVENTS.clear()
        show(client, "GET", url)
        print(f"   events: {[e for e in EVENTS if 'app-wide' not in e]}")
    print("💡 Teardown ran in both cases; the error path rolled back.")


# =============================================================================
# 6. Route-level & App-wide Dependencies 🚧
# =============================================================================
# 🔰 BEGINNER: Sometimes you need a check but not its value, like "must send
# an API key". Put it in the decorator: `dependencies=[Depends(check)]`. Put it
# on FastAPI(...) or an APIRouter to apply it to many routes at once.
#
# 🎓 INTERMEDIATE: These run before the endpoint's own dependencies. If one
# raises, the endpoint never runs. Our app-wide `count_request` (top of file)
# has run on every call in this lesson.


def require_api_key(x_api_key: Annotated[str | None, Header()] = None) -> None:
    if x_api_key != "demo-key":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid API key")


@app.delete("/products/{product_id}", dependencies=[Depends(require_api_key)])
def delete_product(product_id: int):
    return {"deleted": product_id}


def demo_route_dependencies(client: TestClient) -> None:
    print("\n🚧 6. Route-level & App-wide Dependencies")
    EVENTS.clear()
    show(client, "DELETE", "/products/3")
    show(client, "DELETE", "/products/3", headers={"X-API-Key": "demo-key"})
    print(f"💡 Header X-API-Key maps to x_api_key; app-wide dependency ran {len(EVENTS)} times.")


# =============================================================================
# 7. Overriding Dependencies 🔁
# =============================================================================
# 🔰 BEGINNER: Because endpoints *ask* for dependencies rather than create
# them, you can swap one out, e.g. pretend a user is logged in during a test.
# `app.dependency_overrides[original] = replacement`.
#
# 🎓 INTERMEDIATE: Overrides are keyed by the original function object. Clear
# them afterwards (`app.dependency_overrides.clear()`) so tests don't leak
# into each other. Lesson 10 builds a whole test suite on this.


def fake_user() -> dict:
    return {"name": "Test User", "role": "tester"}


def demo_overrides(client: TestClient) -> None:
    print("\n🔁 7. Overriding Dependencies")
    app.dependency_overrides[get_current_user] = fake_user
    show(client, "GET", "/me", headers={"Authorization": "Bearer anything"})
    app.dependency_overrides.clear()
    show(client, "GET", "/me", headers={"Authorization": "Bearer anything"})
    print("💡 With the override no real token was checked; after clear() it is 401 again.")


# =============================================================================
# 8. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                              | Use when                                      |
# |-------------------------------------|-----------------------------------------------|
# | Annotated[T, Depends(func)]         | Shared logic that returns a value             |
# | Annotated[Class, Depends()]         | Reusable parameter groups with methods        |
# | Callable instance  Depends(Obj(x))  | A dependency that needs configuration          |
# | yield dependency                    | Open/close resources (sessions, files, locks) |
# | dependencies=[Depends(check)]       | A check whose return value you don't need     |
# | FastAPI(dependencies=[...])         | Applies to every route                        |
# | app.dependency_overrides            | Tests and local development                   |
#
# ✅ Best practices
# - Keep dependencies small and single-purpose; compose them.
# - Name reusable Annotated types (Pagination, CurrentUser, SessionDep).
# - Use try/finally around yield so cleanup always runs.
# - Use plain `def` for blocking dependencies, `async def` only when awaiting.


# =============================================================================
# 9. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - Depends() injects the result of a function, class or callable instance
# - Sub-dependencies form a tree; each runs once per request
# - yield dependencies give setup/teardown around the endpoint
# - dependencies=[...] runs checks on a route or the whole app
# - dependency_overrides swaps implementations for tests
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Add a `sort` option ("name" or "price") to the pagination dependency.
#   2. Use Pagination in a new GET /categories endpoint.
#   3. Call /me with "Bearer token-bob" and check the result.
# 🎓 INTERMEDIATE:
#   1. Write `require_role("admin")` that returns a dependency; protect DELETE with it.
#   2. Use Depends(get_token, use_cache=False) in get_greeting and count how often it runs.
#   3. Make get_session an async generator (async def + yield). Does anything else change?
#
# 📚 Next: Lesson 06 - Errors & Exception Handlers!


def main() -> None:
    client = TestClient(app)
    print("✅ Lesson 05 ready\n")
    demo_first_dependency(client)
    demo_class_dependencies(client)
    demo_sub_dependencies(client)
    demo_yield_dependencies(client)
    demo_route_dependencies(client)
    demo_overrides(client)
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
