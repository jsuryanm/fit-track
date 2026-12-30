# IPPT Rep Scoring

Counts push-up and sit-up **Reps** from a phone camera and scores them against the IPPT **Scoring Rulebook**,
the way an ELISS rater would. Real-time in the browser.

> **Not an official IPPT tool.** The points tables in `src/ippt/points_tables/` are marked `"verified": false`
> (male servicemen only, copied from a community calculator). Check them against the official tables before
> showing Station Points to anyone as fact.

## How it works

```mermaid
flowchart LR
    cam["Phone camera"] --> pose["YOLO26-pose<br/>(ONNX Runtime Web)"]
    pose --> scorer["Scorer<br/>(TypeScript port)"]
    scorer --> live["Valid Reps, No-counts<br/>+ reasons"]
    live -->|save Attempt| api["FastAPI"]
    api --> db[("Postgres")]
    cam -.->|opt-in Attempt Clip| s3[("S3")]
    db --> hist["History"]
```

The six pipeline stages. Pose (②) is a separate seam; the Scorer itself covers ③–⑥:

```mermaid
flowchart LR
    S1["① Setup Check"] --> S2["② Pose"] --> S3["③ Subject Lock"] --> S4["④ Rep Segmenter"] --> S5["⑤ Rep Judge"] --> S6["⑥ Station Points"]
```

- **Scorer** (`src/ippt/scoring/scorer.py`, ported to `web/src/core/scorer.ts`) is the one deep module: pose frames in,
  Rep verdicts out. Python and TypeScript are held identical by 8 shared parity fixtures (`make fixtures`).
- **Rules judge** decides in production; a learned judge runs in shadow (ADR 0003). Terms are defined in `GLOSSARY.md`.
- Full design: `SPEC.md`; decisions: `docs/adr/`.

## Run it

Full guides: [`docs/running-the-project.md`](docs/running-the-project.md) (setup, datasets, models, commands) and
[`docs/code-guide.md`](docs/code-guide.md) (how the code works).

```bash
uv sync --extra serve --extra api        # Python 3.12+, uv
make test lint                            # pytest + ruff
make web-test web-build                   # vitest + vite build (Node 22)
make rescore-local VIDEO=clip.mp4 STATION=push_up   # needs models/pose.onnx
```

Training and evaluation (GPU + datasets, see `data/LICENSES.md`):

```bash
make data && make train && make eval && make export   # DVC pipeline; eval gate in configs/gate.yaml
```

A model ships only if it passes the gate (SPEC 9.2): PCK@0.1 gain ≥ +5, COCO mAP drop ≤ 2, count MAE ≤ 1.0,
OBO ≥ 0.85, no regression against production.

AWS deployment (infrastructure, deploy workflows, re-score Lambda) is kept on the
[`deployment`](../../tree/deployment) branch.

## Licence

AGPL-3.0-or-later (see `LICENSE`), matching Ultralytics YOLO26 (ADR 0002). Anyone running a modified copy as a
network service must offer its source.
