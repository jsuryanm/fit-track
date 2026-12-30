import json

import numpy as np

from ippt.eval.monitoring import drift_report, emf_line


def test_emf_line_is_one_json_object_with_declared_metrics():
    line = emf_line("push_up", gap=2, conf=0.83219, now_ms=1000)
    doc = json.loads(line)
    declared = [m["Name"] for m in doc["_aws"]["CloudWatchMetrics"][0]["Metrics"]]
    assert declared == ["live_vs_server_gap", "mean_keypoint_conf"]
    assert doc["Station"] == "push_up" and doc["live_vs_server_gap"] == 2
    assert doc["mean_keypoint_conf"] == 0.8322 and doc["_aws"]["Timestamp"] == 1000
    assert "\n" not in line


def test_drift_report_flags_shifted_confidence_and_not_same_distribution():
    rng = np.random.default_rng(0)
    ref = rng.normal(0.8, 0.05, 500)
    same = rng.normal(0.8, 0.05, 500)
    shifted = rng.normal(0.6, 0.05, 500)
    assert drift_report({"mean_keypoint_conf": ref}, {"mean_keypoint_conf": same})["drifted"] == []
    report = drift_report({"mean_keypoint_conf": ref}, {"mean_keypoint_conf": shifted})
    assert report["drifted"] == ["mean_keypoint_conf"]
    assert report["features"]["mean_keypoint_conf"]["psi"] > 0.25
