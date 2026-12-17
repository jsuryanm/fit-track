"""One shared writer for Ultralytics YOLO-pose label lines."""

import numpy as np

# Mirror partner of each COCO-17 keypoint, for horizontal-flip augmentation.
FLIP_IDX = [0, 2, 1, 4, 3, 6, 5, 8, 7, 10, 9, 12, 11, 14, 13, 16, 15]


def yolo_pose_line(box: np.ndarray, xy: np.ndarray, visible: np.ndarray, width: float, height: float) -> str:
    """`0 cx cy w h  x y v ×17`, all normalised to 0-1; v = 2 visible, 0 absent."""
    x1, y1, x2, y2 = (float(v) for v in box)
    parts = [0, (x1 + x2) / 2 / width, (y1 + y2) / 2 / height, (x2 - x1) / width, (y2 - y1) / height]
    for (x, y), vis in zip(xy, visible, strict=True):
        parts += [x / width, y / height, 2] if vis else [0.0, 0.0, 0]
    return " ".join(str(p) if isinstance(p, int) else f"{p:.6f}" for p in parts)
