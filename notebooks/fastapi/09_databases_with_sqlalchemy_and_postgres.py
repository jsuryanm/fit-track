"""
# 🐘 Lesson 09: Databases with SQLAlchemy & PostgreSQL

**FastAPI 0.167+ | Mixed Level Class**

Run it:   python 09_databases_with_sqlalchemy_and_postgres.py

Needs PostgreSQL: `docker compose -f ../docker-compose.yml up -d --wait`
and `DATABASE_URL` in `notebooks/.env` (copy `notebooks/.env.example`).

---

## 🎯 Learning Objectives
By the end of this lesson, you will:
1. Connect to **PostgreSQL** with an **engine** built from **DATABASE_URL**
2. Declare tables with SQLAlchemy 2.x **DeclarativeBase**, **Mapped** and **mapped_column**
3. Give each request its own **Session** through a **yield dependency**
4. Build **CRUD endpoints** that return Pydantic models (**from_attributes**)
5. Turn database errors into **404** and **409** responses
6. Use Postgres features: **JSONB**, **ARRAY** and **INSERT … ON CONFLICT** (upsert) with **RETURNING**

---

## 📖 Table of Contents
1. Setup & Helper
2. Connecting to PostgreSQL 🔌
3. Models & Tables 🧱
4. A Session per Request 🔄
5. Create & Read ✍️
6. Update, Delete & Conflicts 🛠️
7. Postgres Power: JSONB, ARRAY & Upsert 💪
8. Comparison & Best Practices
9. Summary & Exercises
"""

import os
from datetime import datetime
from typing import Annotated

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import MetaData, String, create_engine, func, select, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

app = FastAPI(title="Lesson 09: Databases with SQLAlchemy & PostgreSQL")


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
# 2. Connecting to PostgreSQL 🔌
# =============================================================================
# 🔰 BEGINNER: The *engine* is the phone line to the database. It is built
# from a URL like postgresql://user:password@host:port/dbname. URLs contain
# passwords, so they live in an env file, never in code, and we never print
# them.
#
# We swap the scheme to `postgresql+psycopg://` so SQLAlchemy uses the
# installed psycopg 3 driver. Any query string (e.g. ?sslmode=require for a
# hosted database) is kept, so the same code works locally and in the cloud.
#
# ❌ BAD:  create_engine("postgresql://admin:hunter2@prod-db/shop")  # secret in git
# ✅ GOOD: create_engine(os.environ["DATABASE_URL"] …)                # secret in .env
#
# 🎓 INTERMEDIATE: The engine holds a connection *pool*; create one per app,
# not per request. pool_pre_ping=True checks a pooled connection before use,
# which avoids errors after the server or a proxy dropped idle connections.
# Each lesson works in its own schema (fastapi_09) and drops it at the end.

SCHEMA = "fastapi_09"


def database_url() -> str:
    load_dotenv()  # finds notebooks/.env by walking up from this file
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("⚠️ Set DATABASE_URL in notebooks/.env — see README")
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url.removeprefix(prefix)
    return url


engine = create_engine(database_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def demo_connecting() -> None:
    print("\n🔌 2. Connecting to PostgreSQL")
    with engine.connect() as conn:
        version = conn.execute(text("SHOW server_version")).scalar_one()
        print(f"✅ Connected with driver {engine.dialect.driver!r}, PostgreSQL {version}")
    print(f"💡 Everything in this lesson lives in schema {SCHEMA!r}.")


# =============================================================================
# 3. Models & Tables 🧱
# =============================================================================
# 🔰 BEGINNER: A model class describes one table; each attribute is a column.
# `Mapped[str]` says the Python type, `mapped_column(...)` adds database
# details (length, unique, default). `Mapped[str | None]` means NULL allowed.
#
# ❌ BAD:  Column(Integer, primary_key=True) without types   # 1.x style, untyped
# ✅ GOOD: id: Mapped[int] = mapped_column(primary_key=True)
#
# 🎓 INTERMEDIATE: Putting `MetaData(schema=...)` on the Base places every
# table in our schema. Real projects create tables with Alembic migrations;
# drop_all/create_all is fine for a lesson that rebuilds itself on each run.


class Base(DeclarativeBase):
    metadata = MetaData(schema=SCHEMA)


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    isbn: Mapped[str] = mapped_column(String(13), unique=True)
    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(100), index=True)
    price: Mapped[float]
    tags: Mapped[list[str]] = mapped_column(ARRAY(String(30)), default=list)
    details: Mapped[dict] = mapped_column(JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


def setup_database() -> None:
    with engine.begin() as conn:
        conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{SCHEMA}"'))
    Base.metadata.drop_all(engine)  # start clean on every run
    Base.metadata.create_all(engine)


def drop_schema() -> None:
    with engine.begin() as conn:
        conn.execute(text(f'DROP SCHEMA IF EXISTS "{SCHEMA}" CASCADE'))
    engine.dispose()


def demo_models() -> None:
    print("\n🧱 3. Models & Tables")
    setup_database()
    for column in Book.__table__.columns:
        print(f"   {column.name:<11} {column.type!s:<14} nullable={column.nullable}")
    print(f"✅ Created table {Book.__table__.fullname}")


# =============================================================================
# 4. A Session per Request 🔄
# =============================================================================
# 🔰 BEGINNER: A *session* is a shopping basket for database changes: you
# add, change and delete objects, then `commit()` saves them all at once.
# Each request gets its own fresh session from a yield dependency (Lesson
# 05), and it is always closed afterwards.
#
# 🎓 INTERMEDIATE: `with SessionLocal() as session` closes the session and
# rolls back anything uncommitted, even when the endpoint raises. Plain `def`
# endpoints are right here: psycopg calls block, so FastAPI runs them in its
# thread pool. Pydantic's `from_attributes=True` reads ORM objects directly.


def get_session():
    with SessionLocal() as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


class BookIn(BaseModel):
    isbn: str = Field(pattern=r"^\d{13}$")
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)
    tags: list[str] = []
    details: dict = {}


class BookOut(BookIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class BookUpdate(BaseModel):
    title: str | None = None
    price: float | None = Field(default=None, gt=0)
    tags: list[str] | None = None


def get_book_or_404(session: Session, book_id: int) -> Book:
    book = session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book


# =============================================================================
# 5. Create & Read ✍️
# =============================================================================
# 🔰 BEGINNER: Create = make a Book object, `session.add()`, `commit()`,
# `refresh()` to load database-made values (id, created_at). Read = build a
# `select(...)` statement and run it with `session.scalars(...)`.
#
# ❌ BAD:  session.query(Book).filter(...).all()            # legacy 1.x Query API
# ✅ GOOD: session.scalars(select(Book).where(...)).all()   # 2.x style
#
# 🎓 INTERMEDIATE: Always paginate (`limit`/`offset`) and order explicitly;
# without ORDER BY, Postgres may return rows in any order.


@app.post("/books", status_code=status.HTTP_201_CREATED)
def create_book(book_in: BookIn, session: SessionDep) -> BookOut:
    book = Book(**book_in.model_dump())
    session.add(book)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="ISBN already exists") from None
    session.refresh(book)
    return BookOut.model_validate(book)


@app.get("/books")
def list_books(
    session: SessionDep,
    author: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[BookOut]:
    stmt = select(Book).order_by(Book.id).limit(limit).offset(offset)
    if author:
        stmt = stmt.where(Book.author.ilike(f"%{author}%"))  # bound parameter, not string SQL
    return [BookOut.model_validate(b) for b in session.scalars(stmt)]


@app.get("/books/{book_id}")
def read_book(book_id: int, session: SessionDep) -> BookOut:
    return BookOut.model_validate(get_book_or_404(session, book_id))


SAMPLE_BOOKS = [
    {"isbn": "9780441013593", "title": "Dune", "author": "Frank Herbert", "price": 9.99,
     "tags": ["sci-fi", "classic"], "details": {"format": "paperback", "pages": 412}},
    {"isbn": "9780141439587", "title": "Emma", "author": "Jane Austen", "price": 7.5,
     "tags": ["classic", "romance"], "details": {"format": "hardcover", "pages": 474}},
    {"isbn": "9780547928227", "title": "The Hobbit", "author": "J. R. R. Tolkien", "price": 8.99,
     "tags": ["fantasy"], "details": {"format": "hardcover", "pages": 310}},
]  # fmt: skip


def demo_create_read(client: TestClient) -> None:
    print("\n✍️ 5. Create & Read")
    for book in SAMPLE_BOOKS:
        response = client.post("/books", json=book)
        print(f"✅ POST /books {book['title']!r} → {response.status_code}, id={response.json()['id']}")
    show(client, "GET", "/books/1")
    response = client.get("/books?author=austen")
    print(f"✅ GET /books?author=austen → {[b['title'] for b in response.json()]}")
    response = client.get("/books?limit=2&offset=1")
    print(f"✅ GET /books?limit=2&offset=1 → {[b['title'] for b in response.json()]}")
    show(client, "GET", "/books/999")


# =============================================================================
# 6. Update, Delete & Conflicts 🛠️
# =============================================================================
# 🔰 BEGINNER: Update = load the object, change attributes, commit. Delete =
# `session.delete(obj)`, commit. Unknown IDs get 404; a duplicate unique
# value (ISBN) makes Postgres raise IntegrityError, which we turn into 409.
#
# 🎓 INTERMEDIATE: PATCH applies only the fields the client sent:
# `model_dump(exclude_unset=True)`. After an IntegrityError the session is in
# a failed transaction; `rollback()` before using it again.


@app.patch("/books/{book_id}")
def update_book(book_id: int, changes: BookUpdate, session: SessionDep) -> BookOut:
    book = get_book_or_404(session, book_id)
    for field, value in changes.model_dump(exclude_unset=True).items():
        setattr(book, field, value)
    session.commit()
    return BookOut.model_validate(book)


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int, session: SessionDep) -> None:
    session.delete(get_book_or_404(session, book_id))
    session.commit()


def demo_update_delete(client: TestClient) -> None:
    print("\n🛠️ 6. Update, Delete & Conflicts")
    show(client, "PATCH", "/books/1", json={"price": 11.5})
    show(client, "POST", "/books", json=SAMPLE_BOOKS[0])
    show(client, "DELETE", "/books/3")
    show(client, "DELETE", "/books/3")
    show(client, "PATCH", "/books/1", json={"price": -1})


# =============================================================================
# 7. Postgres Power: JSONB, ARRAY & Upsert 💪
# =============================================================================
# 🔰 BEGINNER: PostgreSQL has column types beyond plain text and numbers:
#
#   ARRAY(String)  → a list in one column; `.contains([...])` finds rows with those items
#   JSONB          → flexible JSON documents; `col["key"].astext` reads a value as text
#   ON CONFLICT    → "insert, or update if it already exists" (upsert) in ONE statement
#   RETURNING      → get the saved row back without a second query
#
# ❌ BAD:  SELECT first, then INSERT or UPDATE   # two round trips, race between them
# ✅ GOOD: insert(Book).values(...).on_conflict_do_update(...).returning(Book)
#
# 🎓 INTERMEDIATE: The `insert` imported from sqlalchemy.dialects.postgresql
# has the on_conflict_* methods. `stmt.excluded` refers to the row you tried
# to insert. Add a GIN index on JSONB/ARRAY columns when you filter on them a lot.


@app.get("/books-by-tag/{tag}")
def books_by_tag(tag: str, session: SessionDep) -> list[str]:
    return list(session.scalars(select(Book.title).where(Book.tags.contains([tag])).order_by(Book.id)))


@app.get("/books-by-format/{book_format}")
def books_by_format(book_format: str, session: SessionDep) -> list[str]:
    stmt = select(Book.title).where(Book.details["format"].astext == book_format).order_by(Book.id)
    return list(session.scalars(stmt))


@app.put("/books/by-isbn/{isbn}")
def upsert_book(isbn: str, book_in: BookIn, session: SessionDep) -> BookOut:
    values = book_in.model_dump() | {"isbn": isbn}
    stmt = insert(Book).values(**values)
    stmt = stmt.on_conflict_do_update(
        index_elements=[Book.isbn],
        set_={"title": stmt.excluded.title, "price": stmt.excluded.price, "tags": stmt.excluded.tags},
    ).returning(Book)
    book = session.scalars(stmt).one()
    session.commit()
    return BookOut.model_validate(book)


def demo_postgres_features(client: TestClient) -> None:
    print("\n💪 7. Postgres Power: JSONB, ARRAY & Upsert")
    show(client, "GET", "/books-by-tag/classic")
    show(client, "GET", "/books-by-format/hardcover")
    new = {"isbn": "9780261103252", "title": "The Lord of the Rings", "author": "J. R. R. Tolkien",
           "price": 19.99, "tags": ["fantasy"]}  # fmt: skip
    response = client.put(f"/books/by-isbn/{new['isbn']}", json=new)
    print(f"✅ upsert (insert) → id={response.json()['id']} price={response.json()['price']}")
    response = client.put(f"/books/by-isbn/{new['isbn']}", json=new | {"price": 15.0})
    print(f"✅ upsert (update) → id={response.json()['id']} price={response.json()['price']}")
    print("💡 Same id both times: the second call updated the existing row.")


# =============================================================================
# 8. Comparison & Best Practices ⚖️
# =============================================================================
# | Option                                  | Use when                                     |
# |-----------------------------------------|----------------------------------------------|
# | Sync engine + def endpoints (this file) | Most apps; simple and well understood        |
# | create_async_engine + AsyncSession      | Very high concurrency with async endpoints   |
# | session.get(Model, id)                  | Lookup by primary key                        |
# | session.scalars(select(...))            | Everything else                              |
# | postgresql.insert(...).on_conflict_*    | Upserts, idempotent imports                  |
# | JSONB column                            | Flexible attributes that vary per row        |
# | Alembic migrations                      | Any real project (not create_all)            |
#
# ✅ Best practices
# - One engine per app; one session per request (yield dependency).
# - DATABASE_URL from the environment; never log it.
# - Separate Pydantic schemas (BookIn / BookOut) from ORM models.
# - Translate IntegrityError into 409, missing rows into 404.
# - Let SQLAlchemy bind parameters; never build SQL with f-strings from user input.


# =============================================================================
# 9. Summary & Exercises 🎉
# =============================================================================
# 🎉 What You Learned
# - An engine built from DATABASE_URL talks to PostgreSQL through psycopg 3
# - DeclarativeBase + Mapped + mapped_column define typed tables
# - A yield dependency gives each request its own Session
# - CRUD with select(), session.get(), add/commit/delete; 404 and 409 errors
# - ARRAY, JSONB and ON CONFLICT … RETURNING are one line each
#
# 💡 Practice Exercises
# 🔰 BEGINNER:
#   1. Add GET /books?max_price=10 using `.where(Book.price <= max_price)`.
#   2. Add a `stock: Mapped[int]` column with default 0 and show it in BookOut.
#   3. PATCH a book's tags and fetch it again.
# 🎓 INTERMEDIATE:
#   1. Add an Author table with a relationship() and return books with their author name.
#   2. Add GET /stats returning count and average price with func.count / func.avg.
#   3. Move the setup into a lifespan handler (Lesson 10) and use Alembic for the table.
#
# 📚 Next: Lesson 10 - Background Tasks, Lifespan & Testing!


def main() -> None:
    print("✅ Lesson 09 ready\n")
    demo_connecting()
    try:
        demo_models()
        client = TestClient(app)
        demo_create_read(client)
        demo_update_delete(client)
        demo_postgres_features(client)
    finally:
        drop_schema()  # leave the database as we found it
        print(f"\n🧹 Dropped schema {SCHEMA!r}")
    print("\n🎉 Lesson complete!")


if __name__ == "__main__":
    main()
