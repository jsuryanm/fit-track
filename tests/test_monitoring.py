
import numpy as np

from ippt.eval.monitoring import drift_report


def test_drift_report_flags_shifted_confidence_and_not_same_distribution():
    rng = np.random.default_rng(0)
    ref = rng.normal(0.8, 0.05, 500)
    same = rng.normal(0.8, 0.05, 500)
    shifted = rng.normal(0.6, 0.05, 500)
    assert drift_report({"mean_keypoint_conf": ref}, {"mean_keypoint_conf": same})["drifted"] == []
    report = drift_report({"mean_keypoint_conf": ref}, {"mean_keypoint_conf": shifted})
    assert report["drifted"] == ["mean_keypoint_conf"]
    assert report["features"]["mean_keypoint_conf"]["psi"] > 0.25
