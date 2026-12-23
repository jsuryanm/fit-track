from types import SimpleNamespace

import numpy as np
import pytest

from ippt.common.exceptions import ModelError
from ippt.inference.pose import RtmPose, crop_matrix, decode_simcc


def simcc(points, conf=0.8):
    """SimCC arrays for one person whose joints sit at `points` in the 192×256 crop."""
    x, y = np.zeros((17, 384), np.float32), np.zeros((17, 512), np.float32)
    for k, (px, py) in enumerate(points):
        x[k, round(px * 2)], y[k, round(py * 2)] = conf, conf + 0.1
    return x, y


def test_crop_matrix_centres_the_box_and_keeps_aspect():
    m = crop_matrix(np.array([100.0, 200, 500, 300]), (192, 256))
    np.testing.assert_allclose(m @ [300, 250, 1], [96, 128])
    assert m[0, 0] == m[1, 1] == pytest.approx(192 / 500)  # 400 px wide box × 1.25 padding


def test_decode_simcc_maps_joints_back_to_the_image():
    truth = np.column_stack([np.linspace(120, 480, 17), np.linspace(210, 290, 17)])
    m = crop_matrix(np.array([100.0, 200, 500, 300]), (192, 256))
    kp = decode_simcc(*simcc(truth * m[0, 0] + m[:, 2]), m)
    assert kp.shape == (17, 3)
    np.testing.assert_allclose(kp[:, :2], truth, atol=0.25 / m[0, 0] + 1e-6)  # half a SimCC bin
    np.testing.assert_allclose(kp[:, 2], 0.8, atol=1e-6)  # the weaker axis


class FakeSession:
    def __init__(self, shape, run):
        self.shape, self._run = shape, run

    def get_inputs(self):
        return [SimpleNamespace(name="input", shape=self.shape)]

    def run(self, _, feeds):
        return self._run(feeds["input"])


def fake_rtmpose(monkeypatch, dets, labels):
    def detect(x):
        assert x.shape == (1, 3, 320, 320) and x.dtype == np.float32
        return np.array([dets], np.float32).reshape(1, -1, 5), np.array([labels])

    def pose(x):
        assert x.shape[1:] == (3, 256, 192) and x.dtype == np.float32
        sx, sy = simcc([(96, 128)] * 17)
        return np.stack([sx] * len(x)), np.stack([sy] * len(x))

    sessions = {
        "det": FakeSession([1, 3, 320, 320], detect),
        "pose": FakeSession(["batch", 3, 256, 192], pose),
    }
    monkeypatch.setattr("ippt.inference.pose._onnx_session", lambda path: sessions[path])
    return RtmPose("pose", "det")


def test_rtmpose_keeps_confident_people_in_image_pixels(monkeypatch):
    dets = [[40, 20, 120, 60, 0.9], [0, 0, 10, 10, 0.1], [0, 0, 50, 50, 0.9]]  # good, weak, not a person
    out = fake_rtmpose(monkeypatch, dets, [0, 0, 1])(np.zeros((360, 640, 3), np.uint8))
    assert len(out) == 1
    np.testing.assert_allclose(out[0].box, [80, 40, 240, 120])  # 640 px wide → detector scale 0.5
    np.testing.assert_allclose(out[0].keypoints[:, :2], [[160, 80]] * 17)  # crop centre = box centre
    assert out[0].score == pytest.approx(0.9) and out[0].track_id is None


def test_rtmpose_returns_nothing_when_nobody_is_found(monkeypatch):
    assert fake_rtmpose(monkeypatch, [], [])(np.zeros((360, 640, 3), np.uint8)) == []


def test_missing_model_file_raises_model_error(tmp_path):
    pytest.importorskip("onnxruntime")
    with pytest.raises(ModelError, match="not found"):
        RtmPose(tmp_path / "pose.onnx", tmp_path / "det.onnx")
