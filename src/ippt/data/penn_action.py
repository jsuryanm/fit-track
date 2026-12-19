"""Penn Action → YOLO-pose. Penn has 13 joints; COCO has 17, so eyes and ears stay absent."""

import shutil
from pathlib import Path

import numpy as np

from ippt.common.exceptions import DataError
from ippt.data.splits import split_by_group
from ippt.data.yolo import FLIP_IDX, yolo_pose_line

# Penn order: head, shoulders, elbows, wrists, hips, knees, ankles (left, right in each pair).
PENN_TO_COCO = [0, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]


def penn_to_coco(joints13: np.ndarray) -> np.ndarray:
    """[13, 3] (x, y, visible) → [17, 3]; head becomes the nose, eyes/ears are all zero."""
    out = np.zeros((17, 3))
    out[PENN_TO_COCO] = joints13
    return out


def penn_label_to_yolo_lines(label: dict, width: float, height: float) -> list[str]:
    """One YOLO-pose line per frame of a Penn Action label (`x`, `y`, `visibility`, `bbox`)."""
    x, y, vis, bbox = (
        np.atleast_2d(np.asarray(label[k], dtype=float)) for k in ("x", "y", "visibility", "bbox")
    )
    lines = []
    for t in range(len(x)):
        kp = penn_to_coco(np.column_stack([x[t], y[t], vis[t]]))
        lines.append(yolo_pose_line(bbox[t], kp[:, :2], kp[:, 2] > 0, width, height))
    return lines


def convert_penn_action(
    root: str | Path, out: str | Path, actions: tuple[str, ...] = ("push_ups", "sit_ups")
) -> None:
    """Write a YOLO-pose dataset (images/, labels/, data.yaml) from the Penn Action folder."""
    from scipy.io import loadmat

    root, out = Path(root), Path(out)
    mats = sorted((root / "labels").glob("*.mat"))
    if not mats:
        raise DataError(f"no Penn Action labels under {root / 'labels'}")
    seqs = []
    for mat in mats:
        label = loadmat(mat, squeeze_me=True)
        if str(label["action"]) in actions:
            seqs.append((mat.stem, label))
    split = split_by_group(seqs, key=lambda s: s[0])
    for name, part in split.items():
        (out / "images" / name).mkdir(parents=True, exist_ok=True)
        (out / "labels" / name).mkdir(parents=True, exist_ok=True)
        for seq, label in part:
            height, width = (float(v) for v in np.atleast_1d(label["dimensions"])[:2])
            frames = sorted((root / "frames" / seq).glob("*.jpg"))
            for frame, line in zip(frames, penn_label_to_yolo_lines(label, width, height), strict=False):
                stem = f"{seq}_{frame.stem}"
                shutil.copy(frame, out / "images" / name / f"{stem}.jpg")
                (out / "labels" / name / f"{stem}.txt").write_text(line + "\n")
    (out / "data.yaml").write_text(
        f"path: {out.resolve()}\ntrain: images/train\nval: images/val\ntest: images/test\n"
        f"kpt_shape: [17, 3]\nflip_idx: {FLIP_IDX}\nnames:\n  0: person\n"
    )
