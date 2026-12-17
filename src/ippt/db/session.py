from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from ippt.settings import get_settings


def make_engine(url: str) -> Engine:
    """Postgres: one pooled connection per Lambda container (Neon's pooler does the rest). SQLite: tests."""
    if url.startswith("sqlite"):
        kwargs = {"connect_args": {"check_same_thread": False}}
        if url in ("sqlite://", "sqlite:///:memory:"):
            kwargs["poolclass"] = StaticPool  # one in-memory DB shared by every connection
        engine = create_engine(url, **kwargs)

        @event.listens_for(engine, "connect")
        def _fk_on(conn, _):  # SQLite ignores ON DELETE CASCADE unless asked
            conn.execute("PRAGMA foreign_keys=ON")

        return engine
    return create_engine(url, pool_size=1, max_overflow=0, pool_pre_ping=True)


@lru_cache
def _engine() -> Engine:
    return make_engine(get_settings().database_url)


@contextmanager
def session_scope() -> Iterator[Session]:
    """One transaction: commit on success, roll back on error."""
    with Session(_engine()) as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
