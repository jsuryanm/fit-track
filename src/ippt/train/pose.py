"""Fine-tune YOLO26-pose with Ultralytics. MLflow logging comes from Ultralytics' own integration
(set MLFLOW_TRACKING_URI to the Neon-backed tracking server)."""

from pathlib import Path

from pydantic import BaseModel

from ippt.common.exceptions import ModelError
from ippt.common.log import get_logger

log = get_logger(__name__)


class PoseTrainConfig(BaseModel):
    base: str = "yolo26n-pose.pt"
    data: str = "data/yolo/penn_action/data.yaml"
    epochs: int = 100
    imgsz: int = 640
    batch: int = 16
    freeze: int | None = None  # freeze the first N layers (set 10 for a light fine-tune)
    project: str = "runs/pose"
    name: str = "yolo26n"


def train_pose(cfg: PoseTrainConfig) -> Path:
    """Fine-tune and return the path of the best weights."""
    try:
        from ultralytics import YOLO
    except ImportError as e:
        raise ModelError("ultralytics is not installed: pip install 'ippt[train]'") from e
    model = YOLO(cfg.base)
    args = cfg.model_dump(exclude={"base"}, exclude_none=True)
    result = model.train(**args)
    save_dir = getattr(result, "save_dir", None)
    if save_dir is None:
        assert model.trainer is not None, "YOLO.train() leaves a trainer behind"
        save_dir = model.trainer.save_dir
    save_dir = Path(save_dir)
    log.info("pose fine-tune done: {}", save_dir)
    return save_dir / "weights" / "best.pt"
