"""Score a recorded Attempt Clip: read frames, run pose, feed the Scorer."""

from collections.abc import Callable
from pathlib import Path

import cv2

from ippt.common.config import Station
from ippt.common.exceptions import DataError
from ippt.common.keypoints import Frame
from ippt.common.log import get_logger
from ippt.inference.pose import PoseEstimator
from ippt.scoring.scorer import AttemptResult, Scorer

log = get_logger(__name__)


def score_video(
    path: str | Path,
    station: Station,
    pose: PoseEstimator,
    scorer_factory: Callable[[], Scorer],
    sample_fps: float = 15,
    age: int | None = None,
) -> AttemptResult:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise DataError(f"cannot open video: {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, round(fps / sample_fps))
    scorer = scorer_factory()
    idx = 0
    try:
        while True:
            ok, image = cap.read()
            if not ok:
                break
            if idx % step == 0:
                h, w = image.shape[:2]
                scorer.process(Frame(round(idx * 1000 / fps), pose(image), w, h))
            idx += 1
    finally:
        cap.release()
    result = scorer.finish(age)
    log.info("scored {} {}: {} valid, {} no-count, {} frames read", path, station, result.valid_reps,
             result.no_counts, idx)
    return result
