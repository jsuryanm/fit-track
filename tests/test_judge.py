import numpy as np
import pytest

from ippt.common.config import default_rulebook, default_scoring
from ippt.data.synth import RepSpec, synth_attempt
from ippt.scoring.features import frame_features
from ippt.scoring.judge import judge_rep

RB = default_rulebook()
CFG = default_scoring()


def rep_feats(station, fault=None, low_conf=False):
    # No lead/tail: those frames hold the clean start position and would sit inside the Rep slice.
    frames = synth_attempt(
        station, [RepSpec(fault=fault)], lead_s=0, tail_s=0, low_conf_reps={0} if low_conf else set()
    )
    return np.array([frame_features(f.detections[0].keypoints) for f in frames])


@pytest.mark.parametrize("station", ["push_up", "sit_up"])
def test_clean_rep_is_valid(station):
    v = judge_rep(station, rep_feats(station), RB, CFG.min_conf, CFG.unclear_frac)
    assert v.result == "valid", v
    assert v.reasons == []
    assert v.judge == "rules"


@pytest.mark.parametrize(
    "station,fault",
    [("push_up", c) for c in ("P1", "P2", "P3", "P4")] + [("sit_up", c) for c in ("S1", "S2", "S3", "S4")],
)
def test_each_fault_gives_exactly_its_reason(station, fault):
    v = judge_rep(station, rep_feats(station, fault), RB, CFG.min_conf, CFG.unclear_frac)
    assert v.result == "no_count"
    assert v.reasons == [fault]


def test_measurements_explain_the_reason():
    v = judge_rep("push_up", rep_feats("push_up", "P1"), RB, CFG.min_conf, CFG.unclear_frac)
    assert v.measurements["P1"] < 160


def test_two_faults_give_both_reasons():
    a = rep_feats("push_up", "P1")
    b = rep_feats("push_up", "P3")
    n = min(len(a), len(b))
    mixed = a[:n].copy()
    mixed[:, 1] = b[:n, 1]  # body line from the sagging Rep
    v = judge_rep("push_up", mixed, RB, CFG.min_conf, CFG.unclear_frac)
    assert v.reasons == ["P1", "P3"]


def test_low_confidence_rep_is_unclear():
    v = judge_rep("push_up", rep_feats("push_up", "P1", low_conf=True), RB, CFG.min_conf, CFG.unclear_frac)
    assert v.result == "unclear"
    assert v.reasons == []
