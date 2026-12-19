"""Per-frame features from one person's keypoints, measured on the side nearer the camera.

Lengths are divided by torso length (shoulder to hip), so features don't depend on how far
the Subject is from the camera, and angles are unsigned, so facing left or right gives the
same numbers.
"""

from typing import Literal

import numpy as np

from ippt.common.keypoints import KP

FEATURE_NAMES: tuple[str, ...] = (
    "elbow_angle",  # shoulder-elbow-wrist, 180 = arm locked straight
    "body_line_angle",  # shoulder-hip-knee, 180 = straight body (knee, so knees-down is P4 not P3)
    "hip_knee_angle",  # hip-knee-ankle, 180 = straight leg
    "torso_floor_angle",  # shoulder-hip line vs horizontal, 0 = lying flat
    "shoulder_above_elbow",  # (elbow_y - shoulder_y) / torso, <= 0 once shoulder is down at elbow height
    "elbow_knee_dist",  # / torso
    "wrist_chest_dist",  # wrist to chest point (1/3 down the torso) / torso
    "conf_min",  # lowest confidence of the near-side joints used
)
N_FEATURES = len(FEATURE_NAMES)

_SIDE_JOINTS = ("SHOULDER", "ELBOW", "WRIST", "HIP", "KNEE", "ANKLE")


def angle(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
    """Angle at b, in degrees, between b->a and b->c."""
    v1, v2 = a - b, c - b
    denom = float(np.linalg.norm(v1) * np.linalg.norm(v2))
    if denom == 0.0:
        return 0.0
    cos = float(np.dot(v1, v2)) / denom
    return float(np.degrees(np.arccos(np.clip(cos, -1.0, 1.0))))


def _side_idx(side: str) -> dict[str, int]:
    prefix = "L_" if side == "left" else "R_"
    return {j: getattr(KP, prefix + j) for j in _SIDE_JOINTS}


def near_side(kp: np.ndarray) -> Literal["left", "right"]:
    """The body side the camera sees best (higher mean confidence)."""
    left = np.mean([kp[i, 2] for i in _side_idx("left").values()])
    right = np.mean([kp[i, 2] for i in _side_idx("right").values()])
    return "left" if left > right else "right"


def frame_features(kp: np.ndarray) -> np.ndarray:
    """FEATURE_NAMES values for one person's [17, 3] keypoints."""
    idx = _side_idx(near_side(kp))
    p = {j: kp[i, :2] for j, i in idx.items()}
    torso = float(np.linalg.norm(p["SHOULDER"] - p["HIP"])) or 1e-6
    dx, dy = p["SHOULDER"] - p["HIP"]
    torso_floor = float(np.degrees(np.arctan2(abs(dy), abs(dx))))
    chest = p["SHOULDER"] + (p["HIP"] - p["SHOULDER"]) / 3.0
    return np.array(
        [
            angle(p["SHOULDER"], p["ELBOW"], p["WRIST"]),
            angle(p["SHOULDER"], p["HIP"], p["KNEE"]),
            angle(p["HIP"], p["KNEE"], p["ANKLE"]),
            torso_floor,
            (p["ELBOW"][1] - p["SHOULDER"][1]) / torso,
            float(np.linalg.norm(p["ELBOW"] - p["KNEE"])) / torso,
            float(np.linalg.norm(p["WRIST"] - chest)) / torso,
            float(min(kp[i, 2] for i in idx.values())),
        ],
        dtype=np.float64,
    )
