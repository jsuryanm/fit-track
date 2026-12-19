import numpy as np
import pytest

from ippt.common.keypoints import KP
from ippt.scoring.features import FEATURE_NAMES, angle, frame_features, near_side


def pushup_top_pose() -> np.ndarray:
    """Right-facing push-up at the top, image coords (y down). Left side half-hidden."""
    kp = np.zeros((17, 3))
    right = {
        "shoulder": (0.60, 0.40), "elbow": (0.60, 0.52), "wrist": (0.60, 0.64),
        "hip": (0.35, 0.47), "knee": (0.22, 0.51), "ankle": (0.10, 0.55),
    }
    for joint, (x, y) in right.items():
        kp[getattr(KP, f"R_{joint.upper()}")] = (x, y, 0.9)
        kp[getattr(KP, f"L_{joint.upper()}")] = (x + 0.01, y + 0.01, 0.3)
    kp[KP.NOSE] = (0.68, 0.38, 0.9)
    return kp


def test_angle_right_angle():
    assert angle(np.array([1.0, 0.0]), np.array([0.0, 0.0]), np.array([0.0, 1.0])) == pytest.approx(90.0)


def test_near_side_picks_confident_side():
    assert near_side(pushup_top_pose()) == "right"


def test_features_scale_invariant():
    kp = pushup_top_pose()
    big = kp.copy()
    big[:, :2] *= 2.0
    np.testing.assert_allclose(frame_features(kp), frame_features(big), atol=1e-6)


def test_features_mirror_invariant():
    kp = pushup_top_pose()
    mirrored = kp.copy()
    mirrored[:, 0] = 1.0 - mirrored[:, 0]
    for left, right in KP.LR_PAIRS:
        mirrored[[left, right]] = mirrored[[right, left]]
    assert near_side(mirrored) == "left"
    np.testing.assert_allclose(frame_features(kp), frame_features(mirrored), atol=1e-6)


def test_top_pose_values():
    f = dict(zip(FEATURE_NAMES, frame_features(pushup_top_pose()), strict=True))
    assert f["elbow_angle"] == pytest.approx(180.0, abs=0.5)
    assert f["body_line_angle"] > 165
    assert f["shoulder_above_elbow"] > 0.3
    assert f["conf_min"] == pytest.approx(0.9)
