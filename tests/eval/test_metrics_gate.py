import json

import numpy as np
import pytest

from ippt.common.config import load_yaml
from ippt.eval.gate import GateTargets, check_gate
from ippt.eval.gate import main as gate_main
from ippt.eval.metrics import bland_altman, count_mae, obo, pck, per_reason_prf


def test_pck_counts_visible_joints_within_threshold():
    gt = np.zeros((1, 17, 3))
    gt[0, :, 2] = 1
    gt[0, 16, 2] = 0  # not visible: ignored
    pred = np.zeros((1, 17, 2))
    pred[0, :4, 0] = 0.05  # within 0.1 × torso(1.0)
    pred[0, 4:8, 0] = 0.2  # outside
    assert pck(pred, gt, np.array([1.0])) == pytest.approx(100 * 12 / 16)
    assert pck(pred, gt, np.array([2.0])) == 100.0  # larger torso → same pixels are closer


def test_count_metrics():
    pred, gt = np.array([10, 12, 8, 20]), np.array([10, 11, 10, 20])
    assert count_mae(pred, gt) == pytest.approx(0.75)
    assert obo(pred, gt) == pytest.approx(0.75)


def test_per_reason_prf():
    pred = [["P1"], ["P1", "P2"], [], ["P2"]]
    gt = [["P1"], ["P1"], ["P2"], []]
    out = per_reason_prf(pred, gt, ["P1", "P2", "P3"])
    assert out["P1"] == {"precision": 1.0, "recall": 1.0, "f1": 1.0}
    assert out["P2"]["precision"] == 0.0 and out["P2"]["recall"] == 0.0 and out["P2"]["f1"] == 0.0
    assert out["P3"] == {"precision": 0.0, "recall": 0.0, "f1": 0.0}  # never predicted, never present


def test_bland_altman():
    bias, lo, hi = bland_altman(np.array([10, 12, 14]), np.array([9, 11, 13]))
    assert bias == 1.0 and lo == hi == 1.0  # constant difference → zero spread


GOOD = {
    "pck": 80.0,
    "coco_map": 49.0,
    "count_mae": 0.8,
    "obo": 0.9,
    "id_switches": 0,
    "browser_fps": 24.0,
    "rescore_s_per_60s": 40.0,
}
BASELINE = {"pck": 70.0, "coco_map": 50.0}
T = GateTargets()


def test_good_candidate_passes_with_no_production_model():
    r = check_gate(GOOD, BASELINE, None, T)
    assert r.passed and all(row.passed for row in r.rows)


@pytest.mark.parametrize(
    ("metric", "bad"),
    [
        ("pck", 74.9),
        ("coco_map", 47.9),
        ("count_mae", 1.1),
        ("obo", 0.8),
        ("id_switches", 1),
        ("browser_fps", 19.0),
        ("rescore_s_per_60s", 61.0),
    ],
)
def test_gate_fails_on_each_target_individually(metric, bad):
    r = check_gate({**GOOD, metric: bad}, BASELINE, None, T)
    assert not r.passed
    assert [row.passed for row in r.rows].count(False) == 1


def test_missing_metric_fails():
    r = check_gate({k: v for k, v in GOOD.items() if k != "obo"}, BASELINE, None, T)
    assert not r.passed


def test_regression_against_production_fails_even_if_targets_pass():
    production = {**GOOD, "count_mae": 0.5}
    r = check_gate(GOOD, BASELINE, production, T)  # 0.8 passes ≤1.0 but is worse than production's 0.5
    assert not r.passed
    assert any(row.name.startswith("no regression") and not row.passed for row in r.rows)
    assert check_gate({**GOOD, "count_mae": 0.4}, BASELINE, production, T).passed


def test_markdown_table_and_cli_exit_codes(tmp_path, capsys):
    path = tmp_path / "metrics.json"
    path.write_text(json.dumps({"candidate": GOOD, "baseline": BASELINE}))
    assert gate_main([str(path)]) == 0
    assert capsys.readouterr().out.startswith("| Check |")
    path.write_text(json.dumps({"candidate": {**GOOD, "obo": 0.5}, "baseline": BASELINE}))
    assert gate_main([str(path)]) == 1


def test_gate_yaml_matches_spec_defaults():
    assert load_yaml("configs/gate.yaml", GateTargets) == GateTargets()
