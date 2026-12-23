import cv2
import numpy as np
import pytest

from ippt.common.config import CONFIG_DIR, default_scoring, load_yaml
from ippt.common.exceptions import ConfigError, DataError
from ippt.common.keypoints import Detection
from ippt.data.synth import RepSpec, synth_attempt
from ippt.eval.compare import CompareConfig, LabelledClip, compare_model, load_clips, markdown


class ReplayPose:
    def __init__(self, frames):
        self.frames = iter(frames)

    def __call__(self, image):
        return [
            Detection(d.box * 64, d.keypoints * [64, 64, 1], d.score) for d in next(self.frames).detections
        ]


def write_video(path, n):
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 30, (64, 64))
    for _ in range(n):
        out.write(np.zeros((64, 64, 3), np.uint8))
    out.release()


def test_no_counts_are_counted_as_reps_not_as_count_errors(tmp_path):
    frames = synth_attempt("push_up", [RepSpec(None)] * 4 + [RepSpec("P1")])
    write_video(tmp_path / "a.avi", len(frames))
    clips = [LabelledClip(tmp_path / "a.avi", "push_up", reps=5, valid_reps=4)]
    out = compare_model(clips, ReplayPose(frames), default_scoring(), sample_fps=30)
    assert out["count_mae"] == 0.0 and out["obo"] == 1.0 and out["valid_rep_mae"] == 0.0
    assert out["missed_frames_pct"] == 0.0 and out["ms_per_frame"] > 0
    assert out["clips"][0]["no_counts"] == 1


def test_min_conf_decides_what_is_unclear(tmp_path):
    frames = synth_attempt("push_up", [RepSpec(None)] * 3)
    write_video(tmp_path / "a.avi", len(frames))
    clips = [LabelledClip(tmp_path / "a.avi", "push_up", reps=3)]
    strict = default_scoring().model_copy(update={"min_conf": 1.1})
    out = compare_model(clips, ReplayPose(frames), strict, sample_fps=30)
    assert out["unclear_pct"] == 100.0 and out["count_mae"] == 0.0 and out["valid_rep_mae"] is None


def test_load_clips_reads_optional_valid_reps(tmp_path):
    (tmp_path / "c.csv").write_text("video,station,reps,valid_reps\na.mp4,push_up,10,8\nb.mp4,sit_up,5,\n")
    a, b = load_clips(tmp_path / "c.csv")
    assert (a.path, a.reps, a.valid_reps) == (tmp_path / "a.mp4", 10, 8)
    assert b.station == "sit_up" and b.valid_reps is None


@pytest.mark.parametrize("body", ["", "a.mp4,pull_up,5\n", "a.mp4,push_up,many\n"])
def test_load_clips_rejects_bad_rows(tmp_path, body):
    (tmp_path / "c.csv").write_text("video,station,reps\n" + body)
    with pytest.raises(DataError):
        load_clips(tmp_path / "c.csv")


def test_shipped_config_is_valid_and_rtmpose_needs_a_detector(tmp_path):
    assert len(load_yaml(CONFIG_DIR / "compare.yaml", CompareConfig).models) == 2
    bad = tmp_path / "bad.yaml"
    bad.write_text("models: [{name: x, kind: rtmpose, pose: p.onnx, min_conf: 0.5}]")
    with pytest.raises(ConfigError):
        load_yaml(bad, CompareConfig)


def test_markdown_shows_missing_metrics_as_na():
    table = markdown({"A": {"count_mae": 1.0}, "B": {"count_mae": 0.5}})
    assert "| Metric | A | B |" in table and "| Count MAE | 1.00 | 0.50 |" in table and "n/a" in table
