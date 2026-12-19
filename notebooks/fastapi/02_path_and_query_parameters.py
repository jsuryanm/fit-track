"""
# 🧭 Lesson 02: Path and Query Parameters

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 02_path_and_query_parameters.py

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Read values from the URL with **path parameters** and let type hints convert them
2. Restrict a path parameter to fixed choices with an **Enum**, and know why **route order** matters
3. Add **query parameters** that are required, optional or have defaults
4. Validate input with **Path()** and **Query()** using **Annotated**
5. Accept **list query parameters** like `?tag=a&tag=b`
6. Group related filters into a **Pydantic query model**

---

## 📖 Table of Contents
1. Setup & Helper
2. Path Parameters 📍
3. Enum Paths & Route Order 🚦
4. Query Parameters ❓
5. Validation with Path() and Query() 🛡️
6. List Query Parameters 📋
7. Query Parameter Models 📦
8. Comparison & Best Practices
9. Summary & Exercises
"""

from enum import StrEnum
from typing import Annotated, Literal

import httpx
from fastapi import FastAPI, Path, Query
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

app = FastAPI(title="Lesson 02: Path and Query Parameters")

# A tiny in-memory "database" of shop items, shared by every section.
ITEMS = [
    {"id": 1, "name": "Coffee Mug", "category": "kitchen", "price": 8.5, "tags": ["gift", "ceramic"]},
    {"id": 2, "name": "Notebook", "category": "office", "price": 3.0, "tags": ["paper"]},
    {"id": 3, "name": "Desk Lamp", "category": "office", "price": 24.0, "tags": ["gift", "light"]},
    {"id": 4, "name": "Teapot", "category": "kitchen", "price": 19.9, "tags": ["ceramic"]},
    {"id": 5, "name": "Stapler", "category": "office", "price": 6.75, "tags": []},
]


# =============================================================================
# 1. Setup & Helper
# =============================================================================
# 🔰 BEGINNER: TestClient lets us call the API like a browser would, without
# starting a server. `show` prints each request and what came back.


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
# 2. Path Parameters 📍
# =============================================================================
# 🔰 BEGINNER: A path parameter is a variable *inside* the URL, like a house
# number in an address. `/items/3` means "item number 3". You write it in
# curly braces in the route, and FastAPI passes it to your function.
#
# The type hint does real work: `item_id: int` makes FastAPI turn the text
# "3" into the number 3, and reject "abc" with a 422 error for you.
#
# ❌ BAD:  def read_item(item_id):        # arrives as a str, you convert by hand
# ✅ GOOD: def read_item(item_id: int):   # converted and validated for you
#
# 🎓 INTERMEDIATE: Everything in a URL is a string. FastAPI builds a Pydantic
# validator from your signature, so the same rules (and error format) apply to
# path, query and body input. A path parameter is always required.


@app.get("/items/{item_id}")
def read_item(item_id: int):  # int → "3" becomes 3, "abc" becomes a 422
    for item in ITEMS:
        if item["id"] == item_id:
            return item
    return {"error": f"no item {item_id}"}


def demo_path_parameters(client: TestClient) -> None:
    print("\n📍 2. Path Parameters")
    show(client, "GET", "/items/3")
    show(client, "GET", "/items/abc")
    print("💡 '3' arrived as an int; 'abc' was rejected before our code ran.")


# =============================================================================
# 3. Enum Paths & Route Order 🚦
# =============================================================================
# 🔰 BEGINNER: Sometimes only a few values make sense, like a category name.
# An Enum lists the allowed values; anything else gets a 422 and /docs shows a
# dropdown.
#
# Routes are checked top to bottom, like reading a list of signs. A fixed path
# such as /categories/featured must come *before* /categories/{category},
# otherwise "featured" would be treated as a category name.
#
# ❌ BAD:  @app.get("/categories/{category}") declared first, then "/categories/featured"
# ✅ GOOD: "/categories/featured" first, then "/categories/{category}"
#
# 🎓 INTERMEDIATE: Subclass `StrEnum` (Python 3.11+) so the value serialises
# as plain text in JSON and in the OpenAPI schema.


class Category(StrEnum):
    kitchen = "kitchen"
    office = "office"


@app.get("/categories/featured")  # declared first, so it wins over {category}
def featured_category():
    return {"featured": Category.kitchen}


@app.get("/categories/{category}")
def items_in_category(category: Category):
    names = [i["name"] for i in ITEMS if i["category"] == category.value]
    return {"category": category, "items": names}


def demo_enum_and_order(client: TestClient) -> None:
    print("\n🚦 3. Enum Paths & Route Order")
    show(client, "GET", "/categories/office")
    show(client, "GET", "/categories/featured")
    show(client, "GET", "/categories/garden")
    print("💡 'featured' hit its own route; 'garden' is not in the Enum.")


# =============================================================================
# 4. Query Parameters ❓
# =============================================================================
# 🔰 BEGINNER: Query parameters come after the `?` in a URL, like
# /search?q=mug&limit=2. They are filters and options, not "which thing".
# Any function argument that is NOT in the path becomes a query parameter.
#
#   - no default           → required   (q: str)
#   - a default value       → optional   (limit: int = 10)
#   - default None          → optional, may be missing (max_price: float | None = None)
#
# ❌ BAD:  /items/kitchen/cheap/10        # options baked into the path
# ✅ GOOD: /search?category=kitchen&max_price=10
#
# 🎓 INTERMEDIATE: `bool` query parameters accept 1/0, true/false, yes/no and
# on/off. Use path params to identify a resource, query params to filter it.


@app.get("/search")
def search(q: str, limit: int = 10, max_price: float | None = None, in_stock_only: bool = False):
    hits = [i for i in ITEMS if q.lower() in i["name"].lower()]
    if max_price is not None:
        hits = [i for i in hits if i["price"] <= max_price]
    return {"q": q, "in_stock_only": in_stock_only, "results": [i["name"] for i in hits[:limit]]}


def demo_query_parameters(client: TestClient) -> None:
    print("\n❓ 4. Query Parameters")
    show(client, "GET", "/search?q=t")
    show(client, "GET", "/search?q=t&max_price=10&limit=1")
    show(client, "GET", "/search?q=t&in_stock_only=yes")
    show(client, "GET", "/search")
    print("💡 Defaults filled the gaps; missing required 'q' gave a 422.")


# =============================================================================
# 5. Validation with Path() and Query() 🛡️
# =============================================================================
# 🔰 BEGINNER: Type hints check the *kind* of value. Path() and Query() check
# its *size and shape*: numbers in a range, strings of a certain length.
# Wrap them in `Annotated[type, Query(...)]` and keep the default after `=`.
#
#   gt / ge / lt / le         → number bounds
#   min_length / max_length   → string length
#   pattern                   → regular expression
#   alias                     → a URL name that isn't a valid Python name
#
# ❌ BAD:  if page < 1: return {"error": "bad page"}       # manual checks everywhere
# ✅ GOOD: page: Annotated[int, Query(ge=1)] = 1            # declared once, documented in /docs
#
# 🎓 INTERMEDIATE: `Annotated` is the recommended style: the function stays
# callable as plain Python (the default is a real value), and the metadata is
# reusable — define `PageSize = Annotated[int, Query(ge=1, le=50)]` once.

PageSize = Annotated[int, Query(ge=1, le=50, description="Items per page")]


@app.get("/shop/items/{item_id}/reviews")
def item_reviews(
    item_id: Annotated[int, Path(gt=0, title="Item ID")],
    page: Annotated[int, Query(ge=1)] = 1,
    size: PageSize = 10,
    sort_by: Annotated[str, Query(alias="sort-by", pattern="^(newest|rating)$")] = "newest",
):
    return {"item_id": item_id, "page": page, "size": size, "sort_by": sort_by}


@app.get("/catalogue")
def catalogue(name: Annotated[str | None, Query(min_length=3, max_length=20)] = None):
    return {"name_filter": name}


def demo_validation(client: TestClient) -> None:
    print("\n🛡️ 5. Validation with Path() and Query()")
    show(client, "GET", "/shop/items/2/reviews?page=2&size=5&sort-by=rating")
    show(client, "GET", "/shop/items/0/reviews")
    show(client, "GET", "/shop/items/2/reviews?size=500")
    show(client, "GET", "/catalogue?name=ab")
    print("💡 Each 422 names the field ('loc') and the rule it broke ('msg').")


# =============================================================================
# 6. List Query Parameters 📋
# =============================================================================
# 🔰 BEGINNER: To accept several values for one name, repeat it in the URL:
# /by-tags?tag=gift&tag=ceramic. Declare it as `list[str]` with Query().
#
# ❌ BAD:  tags: str   then  tags.split(",")     # your own mini-parser
# ✅ GOOD: tag: Annotated[list[str], Query()] = []
#
# 🎓 INTERMEDIATE: Without Query(), a `list[str]` argument would be read as a
# request *body*. Query() tells FastAPI where to look.


@app.get("/by-tags")
def items_by_tags(tag: Annotated[list[str], Query()] = []):  # noqa: B006 - FastAPI copies defaults
    names = [i["name"] for i in ITEMS if all(t in i["tags"] for t in tag)]
    return {"tags": tag, "items": names}


def demo_list_query(client: TestClient) -> None:
    print("\n📋 6. List Query Parameters")
    show(client, "GET", "/by-tags?tag=gift")
    show(client, "GET", "/by-tags?tag=gift&tag=ceramic")
    show(client, "GET", "/by-tags")
    print("💡 Repeating 'tag' built a list; none at all gave the default [].")


# =============================================================================
# 7. Query Parameter Models 📦
# =============================================================================
# 🔰 BEGINNER: When an endpoint has many filters, group them in a Pydantic
# model, like a form with labelled boxes. Declare it with
# `Annotated[MyFilters, Query()]` and FastAPI fills it from the query string.
#
# ❌ BAD:  def list_items(limit, offset, order_by, category, min_price, max_price, ...)
# ✅ GOOD: def list_items(filters: Annotated[ItemFilters, Query()])
#
# 🎓 INTERMEDIATE: Supported since FastAPI 0.115. `extra="forbid"` turns a
# typo like ?limt=5 into a 422 instead of silently ignoring it. The same model
# can be reused by several endpoints.


class ItemFilters(BaseModel):
    model_config = {"extra": "forbid"}

    limit: int = Field(10, gt=0, le=100)
    offset: int = Field(0, ge=0)
    order_by: Literal["name", "price"] = "name"
    category: Category | None = None


@app.get("/products")
def list_products(filters: Annotated[ItemFilters, Query()]):
    rows = [i for i in ITEMS if filters.category is None or i["category"] == filters.category.value]
    rows = sorted(rows, key=lambda i: i[filters.order_by])
    page = rows[filters.offset : filters.offset + filters.limit]
    return {"filters": filters.model_dump(), "items": [i["name"] for i in page]}


def demo_query_models(client: TestClient) -> None:
    print("\n📦 7. Query Parameter Models")
    show(client, "GET", "/products?order_by=price&limit=3")
    show(client, "GET", "/products?category=office&offset=1")
    show(client, "GET", "/products?limt=5")
    print("💡 The typo 'limt' was rejected because the model forbids extras.")


# =============================================================================
# 8. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                         | Use when                                          |
# |--------------------------------|---------------------------------------------------|
# | Path parameter  /items/{id}    | It identifies *which* resource (required)         |
# | Enum path parameter            | Only a fixed set of values is valid               |
# | Query parameter ?q=...         | Filters, sorting, paging, optional switches       |
# | Annotated[..., Query(...)]     | You need bounds, lengths, patterns or an alias    |
# | list[str] + Query()            | One name can appear several times                 |
# | Pydantic model + Query()       | Many related filters, reused across endpoints     |
#
# ✅ Best practices
# - Always type-hint parameters; let FastAPI convert and validate.
# - Declare fixed routes before parameterised ones.
# - Prefer `Annotated` over `= Query(...)` defaults.
# - Put limits on paging (`le=100`) so nobody can ask for a million rows.
# - Read the 422 `detail` list when a request fails — it tells you exactly why.


# =============================================================================
# 9. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - Path parameters identify a resource and are converted by type hints
# - Enums restrict values, and route order decides which route matches
# - Query parameters are required, optional or defaulted by their signature
# - Path() and Query() add bounds, lengths, patterns and aliases
# - list[str] query parameters and Pydantic query models
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Add GET /users/{username} that returns a greeting; limit the name to 3-15 chars.
#   2. Add an `in_stock_only` filter that actually filters (add a "stock" field to ITEMS).
#   3. Call /search with `in_stock_only=maybe` and read the 422 message.
# 🎓 INTERMEDIATE:
#   1. Add `min_price` to ItemFilters and a model validator that rejects min_price > max_price.
#   2. Make /items/{item_id} return a real 404 (hint: HTTPException, coming in Lesson 06).
#   3. Add a `{file_path:path}` route that captures slashes, e.g. /files/docs/a/b.txt.
#
# 📚 Next: Lesson 03 - Request Bodies & Pydantic Models!


def main() -> None:
    client = TestClient(app)
    print("✅ Lesson 02 ready\n")
    demo_path_parameters(client)
    demo_enum_and_order(client)
    demo_query_parameters(client)
    demo_validation(client)
    demo_list_query(client)
    demo_query_models(client)
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
