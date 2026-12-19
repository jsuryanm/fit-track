"""
# 📦 Lesson 03: Request Bodies & Pydantic Models

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 03_request_bodies_and_pydantic_models.py

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Accept JSON input with a **request body** declared as a **Pydantic BaseModel**
2. Add rules to fields with **Field** (lengths, ranges, defaults, examples)
3. Build **nested models** and **lists of models**
4. Mix **body, path and query** parameters in one endpoint, and use **Body(embed=True)**
5. Write custom checks with **field_validator** and **model_validator**
6. Read the **422 error** FastAPI returns when a body is invalid

---

## 📖 Table of Contents
1. Setup & Helper
2. Your First Request Body 📝
3. Field Constraints 📏
4. Nested Models & Lists 🪆
5. Body + Path + Query Together 🧩
6. Custom Validators 🔍
7. Comparison & Best Practices
8. Summary & Exercises
"""

from typing import Annotated

import httpx
from fastapi import Body, FastAPI, Query
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field, field_validator, model_validator

app = FastAPI(title="Lesson 03: Request Bodies & Pydantic Models")

ITEMS: dict[int, dict] = {}  # in-memory store of shop items, filled by POST /items


# =============================================================================
# 1. Setup & Helper
# =============================================================================
# 🔰 BEGINNER: Same helper as every lesson. Pass `json=...` to send a body.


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
# 2. Your First Request Body 📝
# =============================================================================
# 🔰 BEGINNER: Path and query parameters carry small values in the URL. To send
# a whole object (a new shop item with name, price, description...) the client
# puts JSON in the request *body*. You describe its shape with a Pydantic model,
# like a form with labelled boxes, and FastAPI fills it in and checks it.
#
# A parameter whose type is a BaseModel is read from the body.
#
# ❌ BAD:  async def create(request: Request): data = await request.json()  # no checks, no docs
# ✅ GOOD: def create(item: Item)                                           # parsed, validated, documented
#
# 🎓 INTERMEDIATE: The model becomes a JSON Schema in /openapi.json, so /docs
# shows an example body. Missing or wrong-typed fields produce a 422 before
# your function runs. Pydantic v2 coerces "9.5" → 9.5 in lax mode.


class Item(BaseModel):
    name: str
    price: float
    description: str | None = None  # optional, may be omitted
    in_stock: bool = True  # has a default


@app.post("/items")
def create_item(item: Item):
    item_id = len(ITEMS) + 1
    ITEMS[item_id] = item.model_dump()
    return {"id": item_id, **ITEMS[item_id]}


def demo_first_body(client: TestClient) -> None:
    print("\n📝 2. Your First Request Body")
    show(client, "POST", "/items", json={"name": "Coffee Mug", "price": 8.5})
    show(client, "POST", "/items", json={"name": "Teapot", "price": "19.9", "in_stock": False})
    show(client, "POST", "/items", json={"name": "Lamp"})
    print("💡 Defaults filled the gaps, '19.9' became a float, a missing price gave 422.")


# =============================================================================
# 3. Field Constraints 📏
# =============================================================================
# 🔰 BEGINNER: Type hints check the *kind* of value; Field() checks its *size*:
#
#   min_length / max_length   → strings and lists
#   gt / ge / lt / le         → numbers
#   pattern                   → regular expression
#   default / default_factory → what to use when the field is missing
#   examples / description    → shown in /docs
#
# ❌ BAD:  if item.price <= 0: return {"error": "bad price"}   # checks scattered in handlers
# ✅ GOOD: price: float = Field(gt=0)                          # one place, documented
#
# 🎓 INTERMEDIATE: `model_config = {"extra": "forbid"}` rejects unknown keys
# (typos like "pirce"). `str_strip_whitespace=True` trims input. Both are
# common in public APIs.


class Book(BaseModel):
    model_config = {"extra": "forbid", "str_strip_whitespace": True}

    title: str = Field(min_length=1, max_length=100, examples=["Dune"])
    isbn: str = Field(pattern=r"^\d{13}$", description="13 digits, no dashes")
    pages: int = Field(gt=0, le=5000)
    tags: list[str] = Field(default_factory=list, max_length=5)


@app.post("/books")
def create_book(book: Book):
    return {"saved": book}


def demo_field_constraints(client: TestClient) -> None:
    print("\n📏 3. Field Constraints")
    good = {"title": "  Dune  ", "isbn": "9780441013593", "pages": 412, "tags": ["sci-fi"]}
    show(client, "POST", "/books", json=good)
    show(client, "POST", "/books", json={**good, "isbn": "978-0441"})
    show(client, "POST", "/books", json={**good, "pages": 0, "pirce": 9})
    print("💡 Whitespace was stripped; each broken rule is listed separately in 'detail'.")


# =============================================================================
# 4. Nested Models & Lists 🪆
# =============================================================================
# 🔰 BEGINNER: Models can contain other models, like boxes inside boxes. An
# order has a customer and a list of lines; each line has an item and a
# quantity. Pydantic validates every level.
#
# ❌ BAD:  lines: list[dict]          # anything goes inside each dict
# ✅ GOOD: lines: list[OrderLine]     # every line checked
#
# 🎓 INTERMEDIATE: Error `loc` paths point inside the nesting, e.g.
# ["body", "lines", 1, "quantity"], so a client can highlight the exact field.


class Customer(BaseModel):
    name: str
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[a-z]+$")


class OrderLine(BaseModel):
    item: str
    quantity: int = Field(ge=1)
    unit_price: float = Field(gt=0)


class Order(BaseModel):
    customer: Customer
    lines: list[OrderLine] = Field(min_length=1)


@app.post("/orders")
def create_order(order: Order):
    total = sum(line.quantity * line.unit_price for line in order.lines)
    return {"customer": order.customer.name, "lines": len(order.lines), "total": round(total, 2)}


def demo_nested_models(client: TestClient) -> None:
    print("\n🪆 4. Nested Models & Lists")
    order = {
        "customer": {"name": "Ada", "email": "ada@example.com"},
        "lines": [
            {"item": "Notebook", "quantity": 3, "unit_price": 3.0},
            {"item": "Pen", "quantity": 10, "unit_price": 1.2},
        ],
    }
    show(client, "POST", "/orders", json=order)
    order["lines"][1]["quantity"] = 0
    response = client.post("/orders", json=order)
    print(f"❌ POST /orders (bad line) → {response.status_code}, loc = {response.json()['detail'][0]['loc']}")
    print("💡 The error path points at the exact nested field.")


# =============================================================================
# 5. Body + Path + Query Together 🧩
# =============================================================================
# 🔰 BEGINNER: FastAPI decides where each parameter comes from:
#
#   in the path string "{item_id}"  → path parameter
#   a BaseModel type                → request body
#   a simple type (int, str, ...)   → query parameter
#
# Body(embed=True) wraps a single body under its name: {"item": {...}} rather
# than the bare object. Two model parameters are embedded automatically.
#
# 🎓 INTERMEDIATE: `Body()` also turns a plain value into a body key, e.g.
# `importance: Annotated[int, Body(ge=1)]`. Use PUT for a full replacement and
# `item.model_dump(exclude_unset=True)` with PATCH for partial updates.


class Discount(BaseModel):
    percent: float = Field(gt=0, le=90)


@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item, notify: Annotated[bool, Query()] = False):
    ITEMS[item_id] = item.model_dump()
    return {"id": item_id, "notify": notify, **ITEMS[item_id]}


@app.post("/items/{item_id}/sale")
def put_on_sale(item_id: int, item: Item, discount: Discount, note: Annotated[str, Body()] = ""):
    sale_price = round(item.price * (1 - discount.percent / 100), 2)
    return {"id": item_id, "sale_price": sale_price, "note": note}


@app.post("/wishlist")
def add_to_wishlist(item: Annotated[Item, Body(embed=True)]):
    return {"wished": item.name}


def demo_body_path_query(client: TestClient) -> None:
    print("\n🧩 5. Body + Path + Query Together")
    show(client, "PUT", "/items/1?notify=true", json={"name": "Coffee Mug", "price": 9.0})
    sale = {"item": {"name": "Teapot", "price": 20.0}, "discount": {"percent": 25}, "note": "summer"}
    show(client, "POST", "/items/2/sale", json=sale)
    show(client, "POST", "/wishlist", json={"item": {"name": "Desk Lamp", "price": 24.0}})
    show(client, "POST", "/wishlist", json={"name": "Desk Lamp", "price": 24.0})
    print("💡 With embed=True the bare object is rejected: it must sit under 'item'.")


# =============================================================================
# 6. Custom Validators 🔍
# =============================================================================
# 🔰 BEGINNER: Some rules are not just "a number between 1 and 10". For those,
# write a small function:
#
#   @field_validator("field")  → check or clean ONE field
#   @model_validator(mode="after") → check fields TOGETHER (start before end)
#
# Raise ValueError to reject; FastAPI turns it into a 422 with your message.
#
# ❌ BAD:  checking "start < end" inside every endpoint that takes a date range
# ✅ GOOD: a model_validator on the model, so every endpoint gets it
#
# 🎓 INTERMEDIATE: Validators run in the model, not in FastAPI, so the same
# rules apply when you build the model from a CSV row or a queue message.


class PriceRange(BaseModel):
    min_price: float = Field(ge=0)
    max_price: float = Field(ge=0)
    currency: str = "usd"

    @field_validator("currency")
    @classmethod
    def upper_currency(cls, value: str) -> str:
        if len(value) != 3:
            raise ValueError("currency must be a 3-letter code")
        return value.upper()

    @model_validator(mode="after")
    def check_order(self) -> "PriceRange":
        if self.min_price > self.max_price:
            raise ValueError("min_price must not be greater than max_price")
        return self


@app.post("/search/by-price")
def search_by_price(price_range: PriceRange):
    return {"range": price_range}


def demo_validators(client: TestClient) -> None:
    print("\n🔍 6. Custom Validators")
    show(client, "POST", "/search/by-price", json={"min_price": 5, "max_price": 20, "currency": "eur"})
    show(client, "POST", "/search/by-price", json={"min_price": 50, "max_price": 20})
    show(client, "POST", "/search/by-price", json={"min_price": 1, "max_price": 2, "currency": "euro"})
    print("💡 'eur' was cleaned to 'EUR'; the cross-field rule produced its own message.")


# =============================================================================
# 7. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                          | Use when                                        |
# |---------------------------------|-------------------------------------------------|
# | BaseModel parameter             | The client sends a JSON object                  |
# | Field(...)                      | Bounds, lengths, patterns, docs for one field   |
# | Nested models / list[Model]     | Structured data with sub-objects                |
# | Body(embed=True)                | You want {"item": {...}} instead of {...}       |
# | Annotated[int, Body()]          | A single extra value alongside a model          |
# | field_validator                 | Clean or check one field with custom logic      |
# | model_validator(mode="after")   | Rules that compare several fields               |
#
# ✅ Best practices
# - One model per *purpose* (create vs update vs output); Lesson 04 shows why.
# - Put validation in the model, not in the handler.
# - `extra="forbid"` on public input models catches client typos.
# - Use specific types (`EmailStr`, `HttpUrl`, `date`) when available.


# =============================================================================
# 8. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - A BaseModel parameter is read from the JSON body and validated
# - Field() adds bounds, lengths, patterns, defaults and docs
# - Models nest, and errors point inside the nesting
# - FastAPI picks path / query / body from the signature; Body() overrides it
# - field_validator and model_validator express custom rules
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Add a `category` field limited to "kitchen" or "office" (hint: Literal).
#   2. Make `name` at least 2 characters long and try a 1-letter name.
#   3. Send an order with an empty `lines` list and read the error.
# 🎓 INTERMEDIATE:
#   1. Add PATCH /items/{item_id} with an ItemUpdate model where every field is optional,
#      and merge only the fields the client sent (model_dump(exclude_unset=True)).
#   2. Add a field_validator that rejects tags containing spaces.
#   3. Add `model_config = {"json_schema_extra": {"examples": [...]}}` and check /openapi.json.
#
# 📚 Next: Lesson 04 - Response Models & Status Codes!


def main() -> None:
    client = TestClient(app)
    print("✅ Lesson 03 ready\n")
    demo_first_body(client)
    demo_field_constraints(client)
    demo_nested_models(client)
    demo_body_path_query(client)
    demo_validators(client)
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
