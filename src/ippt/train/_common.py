import json
from pathlib import Path

import numpy as np
import torch

from ippt.common.log import get_logger

log = get_logger(__name__)


def seed_everything(seed: int) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)


def record_run(out_dir: Path, name: str, params: dict, history: dict[str, list[float]]) -> None:
    """Write metrics.json next to the checkpoint; also log to MLflow when it is installed."""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "metrics.json").write_text(json.dumps({"params": params, **history}, indent=1))
    try:
        import mlflow
    except ImportError:
        return
    with mlflow.start_run(run_name=name):
        mlflow.log_params({k: str(v) for k, v in params.items()})
        for step in range(len(next(iter(history.values())))):
            mlflow.log_metrics({k: v[step] for k, v in history.items()}, step=step)
