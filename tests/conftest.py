"""Database tests run on a real Postgres, never SQLite.

Locally: `make db-up` (docker-compose.yml). CI: a postgres service. Override with IPPT_TEST_DATABASE_URL.
Every table is created once per run and emptied before each test that asks for `pg_engine`.
"""

import os

import pytest
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from ippt.db.models import Base
from ippt.db.session import make_engine

TEST_DATABASE_URL = os.getenv("IPPT_TEST_DATABASE_URL", "postgresql://ippt:ippt@localhost:5432/ippt_test")


@pytest.fixture(scope="session")
def pg_url() -> str:
    return TEST_DATABASE_URL


@pytest.fixture(scope="session")
def _pg_schema(pg_url):
    engine = make_engine(pg_url, pool_size=5, max_overflow=5)
    try:
        with engine.begin() as conn:
            conn.execute(text("DROP TABLE IF EXISTS alembic_version"))
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
    except OperationalError as e:
        pytest.fail(f"Postgres not reachable at {pg_url}: run `make db-up` ({e.orig})", pytrace=False)
    yield engine
    engine.dispose()


@pytest.fixture
def pg_engine(_pg_schema):
    tables = ", ".join(t.name for t in Base.metadata.sorted_tables)
    with _pg_schema.begin() as conn:
        conn.execute(text(f"TRUNCATE {tables} CASCADE"))
    return _pg_schema
