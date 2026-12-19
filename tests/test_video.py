from types import SimpleNamespace

import cv2
import numpy as np
import pytest

from ippt.common.config import default_rulebook, default_scoring
from ippt.common.keypoints import Detection
from ippt.data.synth import RepSpec, synth_attempt
from ippt.inference.pose import UltralyticsPose, decode_yolo_pose, letterbox
from ippt.inference.video import score_video
from ippt.scoring.scorer import Scorer
from ippt.scoring.segmenter import ThresholdPhaseModel

SIZE = 64  # square, so pixel coordinates keep the synth's angles


class ReplayPose:
    """A fake PoseEstimator: ignores the image and replays synth detections, one frame per call."""

    def __init__(self, frames, step):
        self.frames, self.step, self.calls = frames, step, 0

    def __call__(self, image):
        h, w = image.shape[:2]
        frame = self.frames[min(self.calls * self.step, len(self.frames) - 1)]
        self.calls += 1
        scale = np.array([w, h])
        return [
            Detection(
                box=d.box * np.array([w, h, w, h]),
                keypoints=np.column_stack([d.keypoints[:, :2] * scale, d.keypoints[:, 2]]),
                score=d.score,
            )
            for d in frame.detections
        ]


def blank_video(path, n_frames, fps=30):
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, (SIZE, SIZE))
    for _ in range(n_frames):
        out.write(np.zeros((SIZE, SIZE, 3), np.uint8))
    out.release()


def factory(station="push_up"):
    return lambda: Scorer(
        station, ThresholdPhaseModel(station, default_scoring()), default_rulebook(), default_scoring()
    )


@pytest.mark.parametrize(("sample_fps", "step"), [(30, 1), (15, 2)])
def test_score_video_counts_reps_from_replayed_poses(tmp_path, sample_fps, step):
    frames = synth_attempt("push_up", [RepSpec(None)] * 4 + [RepSpec("P1")])
    path = tmp_path / "attempt.avi"
    blank_video(path, len(frames))
    result = score_video(path, "push_up", ReplayPose(frames, step), factory(), sample_fps=sample_fps, age=22)
    assert (result.valid_reps, result.no_counts) == (4, 1)
    assert result.station_points == 0


def test_score_video_missing_file_raises_data_error(tmp_path):
    from ippt.common.exceptions import DataError

    with pytest.raises(DataError):
        score_video(tmp_path / "nope.mp4", "push_up", ReplayPose([], 1), factory())


def test_letterbox_keeps_aspect_and_reports_scale_and_pad():
    img = np.zeros((720, 1280, 3), np.uint8)
    out, scale, (pad_x, pad_y) = letterbox(img, 640)
    assert out.shape == (640, 640, 3)
    assert scale == 0.5 and pad_x == 0 and pad_y == 140


def test_decode_maps_boxes_and_keypoints_back_to_the_original_image():
    out = np.zeros((1, 300, 57), np.float32)
    out[0, 0, :6] = [100, 240, 300, 400, 0.9, 0]  # x1 y1 x2 y2 score class (letterboxed 640x640)
    out[0, 0, 6:].reshape(17, 3)[:] = [200, 300, 0.8]
    out[0, 1, :6] = [0, 0, 10, 10, 0.1, 0]  # below the score threshold
    dets = decode_yolo_pose(out, scale=0.5, pad=(0, 140), conf_thres=0.25)
    assert len(dets) == 1
    np.testing.assert_allclose(dets[0].box, [200, 200, 600, 520])  # (v - pad) / scale
    np.testing.assert_allclose(dets[0].keypoints[0], [400, 320, 0.8])
    assert dets[0].score == pytest.approx(0.9) and dets[0].track_id is None


def test_ultralytics_result_conversion_keeps_track_ids():
    kp = np.zeros((2, 17, 3), np.float32)
    result = SimpleNamespace(
        boxes=SimpleNamespace(
            xyxy=np.array([[0, 0, 10, 10], [5, 5, 20, 20]], np.float32),
            conf=np.array([0.9, 0.8], np.float32),
            id=np.array([3, 4]),
        ),
        keypoints=SimpleNamespace(data=kp),
    )
    dets = UltralyticsPose.to_detections(result)
    assert [d.track_id for d in dets] == [3, 4]
    assert UltralyticsPose.to_detections(SimpleNamespace(boxes=None, keypoints=None)) == []
