import pytest

from ippt.common.config import default_rulebook, default_scoring
from ippt.data.synth import RepSpec, synth_attempt
from ippt.scoring.judge import RepVerdict
from ippt.scoring.scorer import Scorer
from ippt.scoring.segmenter import ThresholdPhaseModel

MIXED = [RepSpec(None)] * 4 + [RepSpec("P1")] + [RepSpec(None)] * 4 + [RepSpec("P3")]


def make_scorer(station="push_up", cfg=None, learned=None):
    return Scorer(
        station,
        ThresholdPhaseModel(station, cfg or default_scoring()),
        default_rulebook(),
        cfg or default_scoring(),
        learned,
    )


def run(frames, station="push_up", age=None, **kw):
    scorer = make_scorer(station, **kw)
    for f in frames:
        scorer.process(f)
    return scorer.finish(age)


def codes(result):
    return [r.verdict.reasons for r in result.reps]


def test_mixed_attempt_counts_valid_and_no_counts():
    result = run(synth_attempt("push_up", MIXED))
    assert (result.valid_reps, result.no_counts, result.unclear_reps) == (8, 2, 0)
    assert [r.verdict.reasons for r in result.reps if r.verdict.result == "no_count"] == [["P1"], ["P3"]]


@pytest.mark.parametrize("variant", [{"facing": "left"}, {"extra_person": True}])
def test_facing_left_and_walker_give_same_result(variant):
    base = run(synth_attempt("push_up", MIXED))
    other = run(synth_attempt("push_up", MIXED, **variant))
    assert codes(other) == codes(base)
    assert other.valid_reps == base.valid_reps


def test_sit_ups_counted():
    reps = [RepSpec(None)] * 5 + [RepSpec("S1")]
    result = run(synth_attempt("sit_up", reps), "sit_up")
    assert (result.valid_reps, result.no_counts) == (5, 1)
    assert result.reps[-1].verdict.reasons == ["S1"]


def test_half_rep_is_no_count_p2():
    reps = [RepSpec(None)] * 2 + [RepSpec(None, depth=0.5)] + [RepSpec(None)]
    result = run(synth_attempt("push_up", reps))
    assert result.valid_reps == 3
    assert result.reps[2].verdict.result == "no_count"
    assert "P2" in result.reps[2].verdict.reasons


def test_low_confidence_rep_is_unclear_not_counted():
    result = run(synth_attempt("push_up", [RepSpec(None)] * 3, low_conf_reps={1}))
    assert (result.valid_reps, result.unclear_reps) == (2, 1)


def test_time_up_mid_rep_drops_unfinished_rep():
    frames = synth_attempt("push_up", [RepSpec(None)] * 5)
    # Time-up lands in the middle of Rep 4 (index 3): reps start at 0.5 s, ~1.9 s apart.
    cfg = default_scoring().model_copy(update={"attempt_s": 0.5 + 1.9 * 3 + 0.8})
    result = run(frames, cfg=cfg)
    assert result.valid_reps == 3 and len(result.reps) == 3


def test_ignores_frames_after_time_up():
    frames = synth_attempt("push_up", [RepSpec(None)] * 5)
    cfg = default_scoring().model_copy(update={"attempt_s": 3.0})
    assert run(frames, cfg=cfg).valid_reps == 1


class AlwaysNoCount:
    def judge(self, station, feats):
        return RepVerdict("no_count", ["P1"], judge="learned")


def test_shadow_judge_stored_not_counted():
    result = run(synth_attempt("push_up", [RepSpec(None)] * 3), learned=AlwaysNoCount())
    assert result.valid_reps == 3 and result.no_counts == 0
    assert all(r.shadow is not None and r.shadow.judge == "learned" for r in result.reps)


def test_live_count_and_last_rep_update():
    scorer = make_scorer()
    updates = [scorer.process(f) for f in synth_attempt("push_up", [RepSpec(None)] * 2)]
    assert updates[0].count == 0 and updates[-1].count == 2
    assert [u.last_rep.index for u in updates if u.last_rep is not None] == [0, 1]


def test_subject_never_found_is_reported():
    scorer = make_scorer()
    frames = synth_attempt("push_up", [RepSpec(None)])
    for f in frames:
        f.detections.clear()
    assert not scorer.process(frames[0]).subject_found
    assert scorer.finish(None).valid_reps == 0


def test_station_points_with_age():
    result = run(synth_attempt("push_up", [RepSpec(None)] * 3), age=22)
    assert result.station_points == 0 and result.reps_to_next is not None
    assert run(synth_attempt("push_up", [RepSpec(None)] * 3)).station_points is None


def test_result_is_json_serialisable():
    import json

    result = run(synth_attempt("push_up", MIXED), age=22)
    d = result.to_dict()
    assert json.loads(json.dumps(d))["valid_reps"] == 8
