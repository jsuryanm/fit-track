from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from ippt.common.exceptions import ConfigError
from ippt.common.settings import get_settings


def postgres_url(url: str) -> str:
    """Check the URL is Postgres and pin the psycopg 3 driver (plain `postgresql://` means psycopg2)."""
    if not url.startswith(("postgresql://", "postgresql+psycopg://", "postgres://")):
        raise ConfigError(
            "IPPT_DATABASE_URL must be a Postgres URL (postgresql://...); SQLite is not supported"
        )
    return "postgresql+psycopg://" + url.split("://", 1)[1]


def make_engine(url: str, **kwargs) -> Engine:
    """One pooled connection per Lambda container (Neon's pooler does the rest). Tests pass their own pool."""
    opts = {"pool_size": 1, "max_overflow": 0, "pool_pre_ping": True, **kwargs}
    return create_engine(postgres_url(url), **opts)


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
