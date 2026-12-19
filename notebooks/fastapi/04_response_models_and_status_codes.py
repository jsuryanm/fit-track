"""
# 📤 Lesson 04: Response Models & Status Codes

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 04_response_models_and_status_codes.py

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Shape output with a **response_model** or a **return type annotation**
2. Use separate **input and output models** so secrets never leak
3. Trim output with **response_model_exclude_unset** and friends
4. Return the right **status code** (200, 201, 204) using the **status** constants
5. Return a **Response** object directly to set headers or skip validation
6. Document extra outcomes with the **responses=** parameter

---

## 📖 Table of Contents
1. Setup & Helper
2. Response Models 🧾
3. Input vs Output Models 🔐
4. Trimming the Output ✂️
5. Status Codes 🔢
6. Returning a Response Directly 📮
7. Documenting Extra Responses 📘
8. Comparison & Best Practices
9. Summary & Exercises
"""

import httpx
from fastapi import FastAPI, Response, status
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

app = FastAPI(title="Lesson 04: Response Models & Status Codes")


# =============================================================================
# 1. Setup & Helper
# =============================================================================
# 🔰 BEGINNER: Same helper as every lesson; it also copes with empty bodies (204).


def show(client: TestClient, method: str, url: str, **kw) -> httpx.Response:
    response = client.request(method, url, **kw)
    mark = "✅" if response.is_success else "❌"
    try:
        body = response.json()
    except ValueError:  # not JSON (empty, HTML, plain text)
        body = response.text
    print(f"{mark} {method} {url} → {response.status_code} {body!r}")
    return response


# =============================================================================
# 2. Response Models 🧾
# =============================================================================
# 🔰 BEGINNER: A response model is a promise about what comes *out*. Whatever
# your function returns, FastAPI keeps only the fields in the model, checks
# their types, and documents the shape in /docs.
#
# Two ways to declare it:
#   def f() -> Book:                     # return annotation (preferred)
#   @app.get(..., response_model=Book)   # when you return a dict or ORM object
#
# ❌ BAD:  return the raw database row and hope no extra columns leak
# ✅ GOOD: -> BookOut   (only the fields you chose, in the types you chose)
#
# 🎓 INTERMEDIATE: The return annotation drives both validation and the
# schema. If you return something that doesn't fit, it's a server bug, so you
# get a 500 (ResponseValidationError), not a 422.


class Book(BaseModel):
    id: int
    title: str
    price: float


BOOKS = {
    1: {"id": 1, "title": "Dune", "price": 9.99, "supplier_cost": 4.10},
    2: {"id": 2, "title": "Emma", "price": 7.50, "supplier_cost": 2.80},
}


@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int):
    return BOOKS[book_id]  # has supplier_cost, but the response model drops it


@app.get("/books")
def list_books() -> list[Book]:
    return [Book(**row) for row in BOOKS.values()]


def demo_response_models(client: TestClient) -> None:
    print("\n🧾 2. Response Models")
    show(client, "GET", "/books/1")
    show(client, "GET", "/books")
    print("💡 'supplier_cost' is in our data but never reached the client.")


# =============================================================================
# 3. Input vs Output Models 🔐
# =============================================================================
# 🔰 BEGINNER: What a client sends and what you send back are different
# things. A sign-up form contains a password; the reply must never echo it.
# Use one model per direction, sharing common fields through a base class.
#
#   UserBase   → shared fields (username, email)
#   UserIn     → UserBase + password          (request)
#   UserOut    → UserBase + id                (response)
#
# ❌ BAD:  def create_user(user: UserIn) -> UserIn:   # password goes back over the wire
# ✅ GOOD: def create_user(user: UserIn) -> UserOut:
#
# 🎓 INTERMEDIATE: Store a password *hash* (Lesson 08), never the password.
# A UserInDB model (UserBase + hashed_password) keeps that field typed too.


class UserBase(BaseModel):
    username: str = Field(min_length=3)
    email: str


class UserIn(UserBase):
    password: str = Field(min_length=8)


class UserOut(UserBase):
    id: int


@app.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(user: UserIn) -> UserOut:
    return UserOut(id=1, **user.model_dump(exclude={"password"}))


def demo_input_vs_output(client: TestClient) -> None:
    print("\n🔐 3. Input vs Output Models")
    show(
        client,
        "POST",
        "/users",
        json={"username": "ada", "email": "ada@example.com", "password": "s3cret!!x"},
    )
    print("💡 The password went in but did not come out.")


# =============================================================================
# 4. Trimming the Output ✂️
# =============================================================================
# 🔰 BEGINNER: Models with many optional fields produce lots of nulls.
# `response_model_exclude_unset=True` sends only the fields that were really
# set, which keeps responses short.
#
#   response_model_exclude_unset=True   → drop fields left at their default
#   response_model_exclude_none=True    → drop fields whose value is None
#   response_model_include / _exclude   → pick fields by name (prefer a separate model)
#
# 🎓 INTERMEDIATE: Prefer a dedicated output model over include/exclude: it
# shows up correctly in the OpenAPI schema; include/exclude do not.


class Product(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float = 10.5
    tags: list[str] = []


PRODUCTS = {
    "mug": {"name": "Coffee Mug", "price": 8.5},
    "lamp": {"name": "Desk Lamp", "description": "LED", "price": 24.0, "tax": 0.0},
}


@app.get("/products/{key}", response_model=Product, response_model_exclude_unset=True)
def get_product(key: str):
    return PRODUCTS[key]


@app.get("/products/{key}/full", response_model=Product)
def get_product_full(key: str):
    return PRODUCTS[key]


def demo_trimming(client: TestClient) -> None:
    print("\n✂️ 4. Trimming the Output")
    show(client, "GET", "/products/mug/full")
    show(client, "GET", "/products/mug")
    show(client, "GET", "/products/lamp")
    print("💡 exclude_unset kept tax=0.0 for the lamp because it was set explicitly.")


# =============================================================================
# 5. Status Codes 🔢
# =============================================================================
# 🔰 BEGINNER: The status code is the first thing a client checks. The ones
# you will use most:
#
#   200 OK          → here is what you asked for (the default)
#   201 Created     → I made the new thing (POST)
#   204 No Content  → done, nothing to send back (DELETE)
#   400 / 404 / 409 / 422 → client mistakes (Lesson 06)
#
# Set the success code in the decorator. Use the `status` constants rather
# than bare numbers so the meaning is readable.
#
# ❌ BAD:  @app.post("/carts")            # returns 200 for a create
# ✅ GOOD: @app.post("/carts", status_code=status.HTTP_201_CREATED)
#
# 🎓 INTERMEDIATE: To change the code at runtime, declare a `response:
# Response` parameter and set `response.status_code`. FastAPI still serialises
# your return value. A 204 must not have a body.

CARTS: dict[int, list[str]] = {}


@app.post("/carts", status_code=status.HTTP_201_CREATED)
def create_cart():
    cart_id = len(CARTS) + 1
    CARTS[cart_id] = []
    return {"cart_id": cart_id}


@app.delete("/carts/{cart_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cart(cart_id: int) -> None:
    CARTS.pop(cart_id, None)


@app.put("/carts/{cart_id}/items/{item}")
def add_to_cart(cart_id: int, item: str, response: Response):
    cart = CARTS.setdefault(cart_id, [])
    if item in cart:
        return {"cart": cart}  # already there: plain 200
    cart.append(item)
    response.status_code = status.HTTP_201_CREATED  # decided at runtime
    return {"cart": cart}


def demo_status_codes(client: TestClient) -> None:
    print("\n🔢 5. Status Codes")
    show(client, "POST", "/carts")
    show(client, "PUT", "/carts/1/items/mug")
    show(client, "PUT", "/carts/1/items/mug")
    show(client, "DELETE", "/carts/1")
    print(f"💡 status.HTTP_201_CREATED == {status.HTTP_201_CREATED}; the 204 body is empty.")


# =============================================================================
# 6. Returning a Response Directly 📮
# =============================================================================
# 🔰 BEGINNER: Usually you return data and FastAPI builds the response. You
# can also return a Response object yourself when you need full control:
# custom headers, plain text, a different status.
#
#   JSONResponse(content, status_code, headers)
#   PlainTextResponse("hello")
#   Response(content=b"...", media_type="text/csv")
#
# 🎓 INTERMEDIATE: A returned Response skips the response_model entirely: no
# filtering, no validation. Use it on purpose (files, CSV, redirects), not by
# habit. Set `response_class=PlainTextResponse` in the decorator so /docs
# shows the right media type.


@app.get("/books/{book_id}/price-tag", response_class=PlainTextResponse)
def price_tag(book_id: int):
    book = BOOKS[book_id]
    return f"{book['title']}: ${book['price']:.2f}"


@app.get("/books-export.csv")
def export_csv():
    lines = ["id,title,price"] + [f"{b['id']},{b['title']},{b['price']}" for b in BOOKS.values()]
    return Response(content="\n".join(lines), media_type="text/csv")


@app.get("/legacy/books")
def legacy_books():
    return JSONResponse(content={"moved_to": "/books"}, headers={"Deprecation": "true"})


def demo_direct_response(client: TestClient) -> None:
    print("\n📮 6. Returning a Response Directly")
    show(client, "GET", "/books/1/price-tag")
    response = show(client, "GET", "/books-export.csv")
    print(f"   content-type: {response.headers['content-type']}")
    response = show(client, "GET", "/legacy/books")
    print(f"   Deprecation header: {response.headers['deprecation']}")


# =============================================================================
# 7. Documenting Extra Responses 📘
# =============================================================================
# 🔰 BEGINNER: /docs only knows the success response unless you tell it about
# the others. `responses={404: {...}}` adds them to the schema, so client
# developers know what to expect.
#
# 🎓 INTERMEDIATE: Give each extra response a `model` so its body is
# documented too. This only changes the docs; raising the 404 is up to you.


class Message(BaseModel):
    detail: str


@app.get(
    "/shelves/{shelf_id}",
    responses={404: {"model": Message, "description": "Shelf not found"}},
)
def get_shelf(shelf_id: int):
    if shelf_id != 1:
        return JSONResponse(status_code=404, content={"detail": "Shelf not found"})
    return {"shelf_id": 1, "books": [1, 2]}


def demo_documented_responses(client: TestClient) -> None:
    print("\n📘 7. Documenting Extra Responses")
    show(client, "GET", "/shelves/1")
    show(client, "GET", "/shelves/9")
    codes = list(app.openapi()["paths"]["/shelves/{shelf_id}"]["get"]["responses"])
    print(f"💡 Documented response codes: {codes}")


# =============================================================================
# 8. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                            | Use when                                      |
# |-----------------------------------|-----------------------------------------------|
# | -> Model (return annotation)      | You return model instances; cleanest default  |
# | response_model=Model              | You return dicts / ORM objects                |
# | Separate In / Out models          | Input has secrets or server-set fields        |
# | response_model_exclude_unset      | Sparse objects, PATCH-style responses         |
# | status_code=... in decorator      | The success code is always the same           |
# | response: Response parameter      | The code or headers depend on runtime logic   |
# | Return JSONResponse / Response    | Full control: files, CSV, custom headers      |
# | responses={...}                   | Documenting non-success outcomes              |
#
# ✅ Best practices
# - Always declare an output model; it is your security filter.
# - POST that creates → 201, DELETE → 204.
# - Use `status.HTTP_...` names, not magic numbers.


# =============================================================================
# 9. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - response_model / return annotations filter, validate and document output
# - Separate input and output models keep secrets server-side
# - exclude_unset trims defaults out of responses
# - status_code sets success codes; a Response parameter changes them at runtime
# - Returning a Response directly gives full control (and skips the model)
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Add GET /users/{user_id} -> UserOut that returns a stored user.
#   2. Make POST /books return 201 and the created Book.
#   3. Add response_model_exclude_none=True to a route and compare the output.
# 🎓 INTERMEDIATE:
#   1. Return a dict that is missing `price` from get_book. What status do you get and why?
#   2. Return a RedirectResponse from /legacy/books instead of JSON.
#   3. Add a `responses=` entry with a 409 model to POST /users.
#
# 📚 Next: Lesson 05 - Dependencies!


def main() -> None:
    client = TestClient(app)
    print("✅ Lesson 04 ready\n")
    demo_response_models(client)
    demo_input_vs_output(client)
    demo_trimming(client)
    demo_status_codes(client)
    demo_direct_response(client)
    demo_documented_responses(client)
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
