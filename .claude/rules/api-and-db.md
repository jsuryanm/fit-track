---
paths:
  - "services/**"
  - "src/ippt/db/**"
  - "migrations/**"
---

# API and database

- Tests run on SQLite, production on Neon Postgres. JSON columns use `JSON().with_variant(JSONB, "postgresql")`.
- Schema change means a new Alembic revision in `migrations/versions/`, never an edit to `0001_initial.py`.
- Clip upload is opt-in. Any new path that stores or reads clips must check `User.consent_rescore`, and consent withdrawal must delete stored clips.
- After changing request or response models run `make openapi`.
