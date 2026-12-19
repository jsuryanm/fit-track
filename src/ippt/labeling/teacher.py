"""Teacher pseudo-labels: a big pose model (yolo26x-pose) labels frames so the small one can learn."""

from pathlib import Path

import cv2

from ippt.common.exceptions import DataError
from ippt.common.log import get_logger
from ippt.data.yolo import yolo_pose_line
from ippt.inference.pose import PoseEstimator, UltralyticsPose

log = get_logger(__name__)


def teacher_label(
    frames_dir: str | Path,
    weights: str | Path,
    out: str | Path,
    estimator: PoseEstimator | None = None,
    min_conf: float = 0.5,
    kp_conf: float = 0.5,
) -> int:
    """Write one YOLO-pose .txt per image into `out`; returns how many people were labelled."""
    estimator = estimator or UltralyticsPose(weights, track=False)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    total = 0
    for image_path in sorted(p for p in Path(frames_dir).iterdir() if p.suffix.lower() in {".jpg", ".png"}):
        image = cv2.imread(str(image_path))
        if image is None:
            raise DataError(f"cannot read image: {image_path}")
        h, w = image.shape[:2]
        dets = [d for d in estimator(image) if d.score >= min_conf]
        lines = [yolo_pose_line(d.box, d.keypoints[:, :2], d.keypoints[:, 2] >= kp_conf, w, h) for d in dets]
        (out / f"{image_path.stem}.txt").write_text("".join(line + "\n" for line in lines))
        total += len(lines)
    log.info("teacher labelled {} people in {}", total, frames_dir)
    return total
