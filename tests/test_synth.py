import numpy as np

from ippt.data.synth import RepSpec, synth_attempt
from ippt.scoring.features import FEATURE_NAMES, frame_features

EL = FEATURE_NAMES.index("elbow_angle")


def elbow_series(frames):
    return np.array([frame_features(f.detections[0].keypoints)[EL] for f in frames])


def test_deterministic():
    a = synth_attempt("push_up", [RepSpec()] * 2, seed=3)
    b = synth_attempt("push_up", [RepSpec()] * 2, seed=3)
    np.testing.assert_array_equal(a[20].detections[0].keypoints, b[20].detections[0].keypoints)


def test_frame_timing():
    frames = synth_attempt("push_up", [RepSpec(duration_s=1.0)], fps=30, lead_s=0.5, tail_s=0.5)
    assert frames[1].t_ms - frames[0].t_ms == 33
    assert len(frames) == 60


def test_clean_pushup_angles_reach_targets():
    el = elbow_series(synth_attempt("push_up", [RepSpec()]))
    assert el.min() < 80 and el.max() > 165


def test_fault_P1_caps_lockout():
    el = elbow_series(synth_attempt("push_up", [RepSpec(fault="P1")], lead_s=0, tail_s=0))
    assert el.max() < 150


def test_extra_person_adds_detection():
    frames = synth_attempt("push_up", [RepSpec()] * 3, extra_person=True)
    assert max(len(f.detections) for f in frames) == 2
