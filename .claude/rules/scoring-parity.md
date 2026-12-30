---
paths:
  - "src/ippt/scoring/**"
  - "src/ippt/common/**"
  - "web/src/core/**"
  - "configs/**"
---

# Scorer parity

- Python (`src/ippt/scoring/`) and TypeScript (`web/src/core/`) are one algorithm in two languages. A change to either needs the matching change in the other.
- Thresholds come from `configs/*.yaml` through `ippt.common.config`. Do not hardcode numbers in either language.
- Never hand-edit `web/src/core/data/` or any `__fixtures__/`. Run `make fixtures`.
- Done means `make test lint web-test` all pass, not just the side you edited.
- Use `GLOSSARY.md` terms: Attempt, Rep, Valid Rep, No-count, Subject.
