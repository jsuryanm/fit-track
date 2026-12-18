"""
# 🚨 Lesson 06: Errors & Exception Handlers

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 06_errors_and_exception_handlers.py

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Stop a request with **HTTPException**, a detail and optional **headers**
2. Choose the right **4xx status code** (400, 401, 403, 404, 409, 422)
3. Map your own **domain exceptions** to responses with **exception handlers**
4. Reshape FastAPI's **422 validation errors** with a custom handler
5. Wrap the default handlers instead of replacing them
6. Return a safe **500** for unexpected errors without leaking internals

---

## 📖 Table of Contents
1. Setup & Helper
2. HTTPException 🛑
3. Choosing a Status Code 🔢
4. Custom Exceptions & Handlers 🧯
5. Customising Validation Errors (422) 📝
6. Reusing the Default Handlers 🔄
7. Unexpected Errors (500) 💥
8. Comparison & Best Practices
9. Summary & Exercises
"""

import logging
from typing import Annotated

import httpx
from fastapi import FastAPI, HTTPException, Query, Request, status
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("lesson06")
app = FastAPI(title="Lesson 06: Errors & Exception Handlers")

BOOKS = {1: {"id": 1, "title": "Dune", "stock": 3}, 2: {"id": 2, "title": "Emma", "stock": 0}}
SEEN_404: list[str] = []  # filled by the wrapped 404 handler in section 6


# =============================================================================
# 1. Setup & Helper
# =============================================================================
# 🔰 BEGINNER: Same helper as every lesson. It also prints selected headers.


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
# 2. HTTPException 🛑
# =============================================================================
# 🔰 BEGINNER: When something is wrong, *raise* an HTTPException. FastAPI
# stops the request right there and sends {"detail": ...} with your status
# code. It is like a shop assistant saying "sorry, we don't have that".
#
# ❌ BAD:  return {"error": "not found"}            # status is still 200!
# ✅ GOOD: raise HTTPException(status_code=404, detail="Book not found")
#
# 🎓 INTERMEDIATE: `detail` can be any JSON-able value (a dict with an error
# code is common). `headers=` adds response headers, e.g. WWW-Authenticate on
# 401 or Retry-After on 429. Raising (not returning) also works from deep
# inside helper functions and dependencies.


@app.get("/books/{book_id}")
def get_book(book_id: int):
    if book_id not in BOOKS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return BOOKS[book_id]


@app.get("/rate-limited")
def rate_limited():
    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail={"code": "rate_limited", "message": "Slow down"},
        headers={"Retry-After": "30"},
    )


def demo_http_exception(client: TestClient) -> None:
    print("\n🛑 2. HTTPException")
    show(client, "GET", "/books/1")
    show(client, "GET", "/books/42")
    response = show(client, "GET", "/rate-limited")
    print(f"   Retry-After: {response.headers['retry-after']}")


# =============================================================================
# 3. Choosing a Status Code 🔢
# =============================================================================
# 🔰 BEGINNER: The code tells the client *whose* fault it is and what to do.
#
#   400 Bad Request          → the request makes no sense (business rule)
#   401 Unauthorized         → who are you? (missing / bad credentials)
#   403 Forbidden            → I know you, but you may not do this
#   404 Not Found            → no such thing
#   409 Conflict             → clashes with current state (duplicate, out of stock)
#   422 Unprocessable Content→ input failed validation (FastAPI sends this for you)
#   5xx                      → the server's fault, never the client's
#
# ❌ BAD:  status.HTTP_422_UNPROCESSABLE_ENTITY   # old name, deprecated
# ✅ GOOD: status.HTTP_422_UNPROCESSABLE_CONTENT  # current name (RFC 9110)


@app.post("/books/{book_id}/buy")
def buy_book(book_id: int, quantity: Annotated[int, Query(ge=1)] = 1):
    book = get_book(book_id)  # reuse: raises 404 for us
    if quantity > 5:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Max 5 copies per order")
    if book["stock"] < quantity:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Only {book['stock']} in stock")
    book["stock"] -= quantity
    return {"bought": quantity, "left": book["stock"]}


def demo_status_codes(client: TestClient) -> None:
    print("\n🔢 3. Choosing a Status Code")
    show(client, "POST", "/books/1/buy?quantity=2")
    show(client, "POST", "/books/1/buy?quantity=9")
    show(client, "POST", "/books/2/buy")
    show(client, "POST", "/books/1/buy?quantity=0")
    print("💡 400 = bad request, 409 = conflicts with stock, 422 = failed validation.")


# =============================================================================
# 4. Custom Exceptions & Handlers 🧯
# =============================================================================
# 🔰 BEGINNER: Your business code shouldn't need to know about HTTP. Raise
# your own exception (e.g. OutOfStock) and register ONE handler that turns it
# into a response. Every endpoint then gets the same error format for free.
#
# ❌ BAD:  try/except OutOfStock → HTTPException copied into every endpoint
# ✅ GOOD: @app.exception_handler(OutOfStock) once
#
# 🎓 INTERMEDIATE: Handlers match by class, including subclasses, so a base
# `ShopError` with a `status_code` attribute can cover a whole family.


class ShopError(Exception):
    status_code = status.HTTP_400_BAD_REQUEST
    code = "shop_error"

    def __init__(self, message: str):
        self.message = message


class OutOfStock(ShopError):
    status_code = status.HTTP_409_CONFLICT
    code = "out_of_stock"


class CouponExpired(ShopError):
    code = "coupon_expired"


@app.exception_handler(ShopError)
async def shop_error_handler(request: Request, exc: ShopError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code, "message": exc.message, "path": request.url.path}},
    )


def reserve(book_id: int) -> None:  # plain business function, knows nothing about HTTP
    if BOOKS[book_id]["stock"] == 0:
        raise OutOfStock(f"{BOOKS[book_id]['title']} is sold out")


@app.post("/books/{book_id}/reserve")
def reserve_book(book_id: int, coupon: str | None = None):
    if coupon == "SUMMER2020":
        raise CouponExpired("This coupon ended in 2020")
    reserve(book_id)
    return {"reserved": book_id}


def demo_custom_handlers(client: TestClient) -> None:
    print("\n🧯 4. Custom Exceptions & Handlers")
    show(client, "POST", "/books/1/reserve")
    show(client, "POST", "/books/2/reserve")
    show(client, "POST", "/books/1/reserve?coupon=SUMMER2020")
    print("💡 Two different exceptions, one handler, one error format.")


# =============================================================================
# 5. Customising Validation Errors (422) 📝
# =============================================================================
# 🔰 BEGINNER: When input fails validation, FastAPI raises
# RequestValidationError and sends a detailed 422. You can register a handler
# for it to change the shape, e.g. a simpler list of "field: message".
#
# 🎓 INTERMEDIATE: `exc.errors()` gives the same list FastAPI would send.
# Don't echo `input` back blindly: it may contain passwords. Keep 422 as the
# code, so clients and generated SDKs still recognise it.


class Review(BaseModel):
    rating: int = Field(ge=1, le=5)
    text: str = Field(min_length=5)


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    problems = [f"{'.'.join(str(p) for p in e['loc'][1:])}: {e['msg']}" for e in exc.errors()]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"error": {"code": "invalid_input", "problems": problems}},
    )


@app.post("/books/{book_id}/reviews", status_code=status.HTTP_201_CREATED)
def add_review(book_id: int, review: Review):
    return {"book_id": book_id, **review.model_dump()}


def demo_validation_errors(client: TestClient) -> None:
    print("\n📝 5. Customising Validation Errors (422)")
    show(client, "POST", "/books/1/reviews", json={"rating": 5, "text": "Loved it"})
    show(client, "POST", "/books/1/reviews", json={"rating": 9, "text": "ok"})
    show(client, "POST", "/books/abc/reviews", json={"rating": 3, "text": "Fine book"})
    print("💡 Same validation rules, friendlier shape.")


# =============================================================================
# 6. Reusing the Default Handlers 🔄
# =============================================================================
# 🔰 BEGINNER: Sometimes you only want to *add* something (logging, a
# counter) and keep FastAPI's normal response. Import the default handler
# from fastapi.exception_handlers and call it at the end of yours.
#
# 🎓 INTERMEDIATE: Register the handler for Starlette's HTTPException, not
# FastAPI's: Starlette raises its own for unknown routes (404) and wrong
# methods (405), and FastAPI's HTTPException subclasses it, so one handler
# covers both.


@app.exception_handler(StarletteHTTPException)
async def logging_http_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == status.HTTP_404_NOT_FOUND:
        SEEN_404.append(request.url.path)
    return await http_exception_handler(request, exc)


def demo_default_handlers(client: TestClient) -> None:
    print("\n🔄 6. Reusing the Default Handlers")
    SEEN_404.clear()
    show(client, "GET", "/no-such-page")
    show(client, "GET", "/books/99")
    print(f"💡 Responses unchanged, but we recorded the 404 paths: {SEEN_404}")


# =============================================================================
# 7. Unexpected Errors (500) 💥
# =============================================================================
# 🔰 BEGINNER: Bugs happen. A handler for plain `Exception` logs the details
# for you and sends the client a short, safe message. Never send a stack
# trace to a client: it can reveal file paths, SQL or secrets.
#
# ❌ BAD:  return {"error": str(exc), "trace": traceback.format_exc()}
# ✅ GOOD: logger.exception(...); return 500 {"error": "internal_error", "request": ...}
#
# 🎓 INTERMEDIATE: TestClient re-raises server exceptions by default so tests
# fail loudly. Use TestClient(app, raise_server_exceptions=False) to see the
# real 500 response a client would get.


@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled error on %s: %r", request.url.path, exc)
    return JSONResponse(status_code=500, content={"error": {"code": "internal_error"}})


@app.get("/reports/average-price")
def average_price():
    free_books: list[float] = []
    return {"average": sum(free_books) / len(free_books)}  # bug: ZeroDivisionError


def demo_unexpected_errors() -> None:
    print("\n💥 7. Unexpected Errors (500)")
    safe_client = TestClient(app, raise_server_exceptions=False)
    show(safe_client, "GET", "/reports/average-price")
    try:
        TestClient(app).get("/reports/average-price")
    except ZeroDivisionError as exc:
        print(f"💡 The default TestClient re-raised the real bug for us: {exc!r}")


# =============================================================================
# 8. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                                     | Use when                                   |
# |--------------------------------------------|--------------------------------------------|
# | raise HTTPException(...)                   | Inside endpoints/dependencies, quick stop  |
# | Custom exception + @app.exception_handler  | Business errors used in many places        |
# | Handler for RequestValidationError         | Changing the shape of 422 responses        |
# | Wrap fastapi.exception_handlers.*          | Add logging/metrics, keep default output   |
# | Handler for Exception                      | Last-resort safe 500 + logging             |
#
# ✅ Best practices
# - Raise, don't return, errors; keep the status code honest.
# - One consistent error shape across the API (document it with responses=).
# - Log details server-side; send clients short, safe messages.
# - Business code raises domain exceptions; handlers translate to HTTP.


# =============================================================================
# 9. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - HTTPException stops a request with a status, detail and headers
# - Each 4xx code has a meaning; 422 comes from validation
# - Exception handlers map your own exceptions to responses
# - Validation and HTTP handlers can be replaced or wrapped
# - A catch-all handler gives safe 500s
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Make DELETE /books/{book_id} raise 404 for unknown books.
#   2. Add a `NotEnoughCredit` ShopError subclass with status 402.
#   3. Send a review without "text" and read the custom 422.
# 🎓 INTERMEDIATE:
#   1. Add a request ID to every error body (hint: Lesson 07 middleware + request.state).
#   2. Return RFC 9457 "problem+json" bodies (type, title, status, detail) from shop_error_handler.
#   3. Write a test asserting /reports/average-price never leaks "ZeroDivisionError".
#
# 📚 Next: Lesson 07 - Middleware & CORS!


def main() -> None:
    client = TestClient(app)
    print("✅ Lesson 06 ready\n")
    demo_http_exception(client)
    demo_status_codes(client)
    demo_custom_handlers(client)
    demo_validation_errors(client)
    demo_default_handlers(client)
    demo_unexpected_errors()
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
