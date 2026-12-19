"""Extract frames from a video at a fixed rate (for teacher labelling and Label Studio)."""

from pathlib import Path

import cv2

from ippt.common.exceptions import DataError


def extract_frames(video: str | Path, out_dir: str | Path, fps: float = 5) -> list[Path]:
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise DataError(f"cannot open video: {video}")
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, round(src_fps / fps))
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths, idx = [], 0
    while True:
        ok, image = cap.read()
        if not ok:
            break
        if idx % step == 0:
            paths.append(out_dir / f"{Path(video).stem}_{idx:06d}.jpg")
            cv2.imwrite(str(paths[-1]), image)
        idx += 1
    cap.release()
    return paths
