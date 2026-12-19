---
paths:
  - "services/**"
  - "src/ippt/db/**"
  - "migrations/**"
---

# API and database

- Postgres only, no SQLite, in tests too (`make db-up`; fixtures in tests/conftest.py). Prod is Neon Postgres. JSON columns are plain `JSONB`/`ARRAY`.
- Schema change means a new Alembic revision in `migrations/versions/`, never an edit to `0001_initial.py`.
- Clip upload is opt-in. Any new path that stores or reads clips must check `User.consent_rescore`, and consent withdrawal must delete stored clips.
- After changing request or response models run `make openapi`.
