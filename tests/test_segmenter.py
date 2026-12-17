import numpy as np
import pytest

from ippt.features import frame_features
from ippt.segmenter import RepSegmenter, ThresholdPhaseModel
from ippt.synth import RepSpec, synth_attempt


def run(station, reps, **kw):
    frames = synth_attempt(station, reps, **kw)
    feats = np.array([frame_features(f.detections[0].keypoints) for f in frames])
    model = ThresholdPhaseModel(station)
    seg = RepSegmenter(station)
    spans = []
    for i, f in enumerate(frames):
        span = seg.update(f.t_ms, model.predict(feats[: i + 1]))
        if span:
            spans.append(span)
    return spans


@pytest.mark.parametrize("station", ["push_up", "sit_up"])
def test_ten_clean_reps_give_ten_spans(station):
    spans = run(station, [RepSpec()] * 10)
    assert len(spans) == 10
    assert all(s.reached_bottom for s in spans)
    assert all(s.end_ms > s.start_ms for s in spans)


@pytest.mark.parametrize("station", ["push_up", "sit_up"])
def test_half_rep_is_still_a_span_without_bottom(station):
    spans = run(station, [RepSpec(), RepSpec(depth=0.5), RepSpec()])
    assert len(spans) == 3
    assert [s.reached_bottom for s in spans] == [True, False, True]


def test_two_frame_flicker_adds_no_rep():
    seg = RepSegmenter("push_up", min_phase_frames=3)
    phases = ["top"] * 10 + ["going_down"] * 2 + ["top"] * 10  # a 2-frame twitch
    spans = [s for i, p in enumerate(phases) if (s := seg.update(i * 33, p))]
    assert spans == []


def test_unfinished_rep_is_not_emitted():
    seg = RepSegmenter("push_up")
    phases = ["top"] * 5 + ["going_down"] * 8 + ["bottom"] * 8  # time-up while at the bottom
    assert [s for i, p in enumerate(phases) if (s := seg.update(i * 33, p))] == []
