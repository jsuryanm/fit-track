import cv2
import numpy as np

from ippt.common.config import default_rulebook, default_scoring
from ippt.common.keypoints import Detection
from ippt.data.synth import RepSpec, synth_attempt
from ippt.eval.e1 import summarise_e1
from ippt.eval.run import evaluate_counts, evaluate_pose_pck, id_switches, load_yolo_pose_samples
from ippt.scoring.scorer import Scorer
from ippt.scoring.segmenter import ThresholdPhaseModel


class ReplayPose:
    def __init__(self, frames):
        self.frames, self.i = frames, 0

    def __call__(self, image):
        f = self.frames[min(self.i, len(self.frames) - 1)]
        self.i += 1
        h, w = image.shape[:2]
        s = np.array([w, h])
        return [
            Detection(
                d.box * [w, h, w, h], np.column_stack([d.keypoints[:, :2] * s, d.keypoints[:, 2]]), d.score
            )
            for d in f.detections
        ]


def write_video(path, n):
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 30, (64, 64))
    for _ in range(n):
        out.write(np.zeros((64, 64, 3), np.uint8))
    out.release()


def test_evaluate_counts_reports_mae_obo_and_time(tmp_path):
    frames = synth_attempt("push_up", [RepSpec(None)] * 4)
    write_video(tmp_path / "a.avi", len(frames))
    cfg = default_scoring()

    def factory():
        return Scorer("push_up", ThresholdPhaseModel("push_up", cfg), default_rulebook(), cfg)

    clips = [(tmp_path / "a.avi", "push_up", 5)]  # truth says 5, system counts 4
    out = evaluate_counts(clips, lambda: ReplayPose(frames), factory, sample_fps=30)
    assert out["count_mae"] == 1.0 and out["obo"] == 1.0
    assert out["rescore_s_per_60s"] >= 0.0


def test_id_switches_zero_with_a_walker_crossing():
    frames = synth_attempt("push_up", [RepSpec(None)] * 4, extra_person=True)
    assert id_switches(frames, truth=lambda f: f.detections[0]) == 0


def test_id_switches_counts_frames_where_the_lock_follows_someone_else():
    clean = synth_attempt("push_up", [RepSpec(None)] * 4, extra_person=True)
    truth_by_t = {f.t_ms: f.detections[0] for f in clean}
    frames = synth_attempt("push_up", [RepSpec(None)] * 4, extra_person=True)
    walker = next(f.detections[1] for f in frames if len(f.detections) == 2)
    for f in frames[20:25]:  # the Subject's box now carries someone else's keypoints
        f.detections = [Detection(f.detections[0].box, walker.keypoints, 0.9)]
    assert id_switches(frames, truth=lambda f: truth_by_t[f.t_ms]) == 5


def test_pose_pck_with_labels_on_disk(tmp_path):
    (tmp_path / "images" / "test").mkdir(parents=True)
    (tmp_path / "labels" / "test").mkdir(parents=True)
    cv2.imwrite(str(tmp_path / "images" / "test" / "a.jpg"), np.zeros((100, 200, 3), np.uint8))
    kp = " ".join("0.5 0.5 2" for _ in range(17))
    (tmp_path / "labels" / "test" / "a.txt").write_text(f"0 0.5 0.5 0.2 0.4 {kp}\n")
    samples = load_yolo_pose_samples(tmp_path, "test")
    assert len(samples) == 1 and samples[0][1].shape == (17, 3)
    perfect = lambda img: [Detection(np.array([0, 0, 1.0, 1.0]), samples[0][1].copy(), 1.0)]  # noqa: E731
    assert evaluate_pose_pck(perfect, samples) == 100.0
    assert evaluate_pose_pck(lambda img: [], samples) == 0.0


def test_e1_picks_the_angle_with_lower_count_error():
    rows = [
        {"angle": "side", "count_abs_err": 0.5, "joint_conf": 0.8},
        {"angle": "side", "count_abs_err": 0.7, "joint_conf": 0.8},
        {"angle": "diagonal", "count_abs_err": 1.5, "joint_conf": 0.9},
    ]
    s = summarise_e1(rows)
    assert s["winner"] == "side"
    assert s["by_angle"]["side"]["count_mae"] == 0.6 and s["by_angle"]["diagonal"]["joint_conf"] == 0.9
    assert "side" in s["markdown"] and "ADR" in s["markdown"]
