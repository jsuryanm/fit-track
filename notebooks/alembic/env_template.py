"""The `env.py` used by the Alembic course notebooks. Notebook 02 explains it line by line.

Alembic runs this file every time you call `alembic upgrade`, `alembic revision --autogenerate` and so on.
It answers three questions: where is the database, what should it look like, and how do we run migrations.
"""

import os
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import create_engine, pool

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)  # logging settings from alembic.ini

# 1. WHERE is the database? From the environment, so no password ever lands in a file under git.
url = os.environ["DATABASE_URL"].replace("postgresql://", "postgresql+psycopg://", 1)

# 2. Course trick: every lesson works inside its own schema. `search_path` makes that schema the
#    default, so migrations can say "products" instead of "alembic_03.products".
schema = os.environ["ALEMBIC_SCHEMA"]
connect_args = {"options": f"-csearch_path={schema}"}

# 3. WHAT should it look like? Autogenerate compares the database with this metadata.
#    Lessons that use autogenerate put a `models.py` with a `Base` next to alembic.ini.
target_metadata = None
if Path("models.py").exists():
    from models import Base  # alembic puts the project folder on sys.path (prepend_sys_path = .)

    target_metadata = Base.metadata

# Options shared by online and offline runs.
OPTIONS = {
    "target_metadata": target_metadata,
    "compare_type": True,  # notice a column changing from VARCHAR(50) to VARCHAR(100)
    "compare_server_default": True,  # notice a changed DEFAULT
}


def run_migrations_offline() -> None:
    """`alembic upgrade head --sql`: print the SQL instead of running it (no connection needed)."""
    context.configure(url=url, literal_binds=True, dialect_opts={"paramstyle": "named"}, **OPTIONS)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """The normal case: connect, open a transaction, run every pending migration inside it."""
    engine = create_engine(url, poolclass=pool.NullPool, connect_args=connect_args)
    with engine.connect() as connection:
        context.configure(connection=connection, **OPTIONS)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
