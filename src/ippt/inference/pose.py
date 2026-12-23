"""Stage ②: pose adapters. Each turns an image into Detections (box + 17 COCO keypoints).

`PoseEstimator` is the seam: the Scorer never sees an image. UltralyticsPose runs the fine-tuned
YOLO26-pose weights with ByteTrack (training box, tests, quick demos); OnnxPose runs the exported
model with onnxruntime only (re-scoring Lambda, no torch). RtmPose is the comparison model (ADR 0005):
a top-down pair, RTMDet finds people and RTMPose places the joints of each one.
"""

from pathlib import Path
from typing import Protocol

import numpy as np

from ippt.common.exceptions import ModelError
from ippt.common.keypoints import Detection


class PoseEstimator(Protocol):
    def __call__(self, image: np.ndarray) -> list[Detection]:
        """BGR image [H, W, 3] → one Detection per person, in image pixels."""
        ...


def _arr(x) -> np.ndarray:
    return x.cpu().numpy() if hasattr(x, "cpu") else np.asarray(x)


class UltralyticsPose:
    def __init__(self, weights: str | Path, track: bool = True):
        try:
            from ultralytics import YOLO
        except ImportError as e:
            raise ModelError("ultralytics is not installed: pip install 'ippt[train]'") from e
        self.model, self.track = YOLO(str(weights)), track

    def __call__(self, image: np.ndarray) -> list[Detection]:
        results: list
        if self.track:  # ByteTrack keeps ids stable between frames
            results = list(self.model.track(image, tracker="bytetrack.yaml", persist=True, verbose=False))
        else:
            results = list(self.model(image, verbose=False))
        result = results[0]
        return self.to_detections(result)

    @staticmethod
    def to_detections(result) -> list[Detection]:
        if result.boxes is None or result.keypoints is None:
            return []
        boxes, conf, kps = _arr(result.boxes.xyxy), _arr(result.boxes.conf), _arr(result.keypoints.data)
        ids = None if result.boxes.id is None else _arr(result.boxes.id)
        return [
            Detection(boxes[i], kps[i], float(conf[i]), None if ids is None else int(ids[i]))
            for i in range(len(boxes))
        ]


def letterbox(image: np.ndarray, size: int) -> tuple[np.ndarray, float, tuple[int, int]]:
    """Resize keeping aspect ratio and pad to size×size. Returns (image, scale, (pad_x, pad_y))."""
    import cv2

    h, w = image.shape[:2]
    scale = min(size / h, size / w)
    nw, nh = round(w * scale), round(h * scale)
    resized = cv2.resize(image, (nw, nh), interpolation=cv2.INTER_LINEAR)
    pad_x, pad_y = (size - nw) // 2, (size - nh) // 2
    out = np.full((size, size, 3), 114, np.uint8)
    out[pad_y : pad_y + nh, pad_x : pad_x + nw] = resized
    return out, scale, (pad_x, pad_y)


def decode_yolo_pose(
    out: np.ndarray, scale: float, pad: tuple[int, int], conf_thres: float = 0.25
) -> list[Detection]:
    """Decode YOLO26's NMS-free output [N, 6 + 17*3] = x1 y1 x2 y2 score class + 17×(x, y, conf)."""
    rows = out.reshape(-1, out.shape[-1])
    rows = rows[rows[:, 4] >= conf_thres]
    offset = np.array([pad[0], pad[1]], np.float32)
    dets = []
    for r in rows:
        box = np.concatenate([(r[0:2] - offset) / scale, (r[2:4] - offset) / scale])
        kp = r[6:].reshape(17, 3).copy()
        kp[:, :2] = (kp[:, :2] - offset) / scale
        dets.append(Detection(box.astype(np.float64), kp.astype(np.float64), float(r[4])))
    return dets


def _onnx_session(path: str | Path):
    try:
        import onnxruntime as ort
    except ImportError as e:
        raise ModelError("onnxruntime is not installed: pip install 'ippt[serve]'") from e
    if not Path(path).exists():
        raise ModelError(f"pose model not found: {path}")
    return ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])


class OnnxPose:
    def __init__(self, path: str | Path, imgsz: int = 640, conf_thres: float = 0.25):
        self.session = _onnx_session(path)
        self.input_name = self.session.get_inputs()[0].name
        self.imgsz, self.conf_thres = imgsz, conf_thres

    def __call__(self, image: np.ndarray) -> list[Detection]:
        boxed, scale, pad = letterbox(image, self.imgsz)
        x = boxed[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255.0  # BGR→RGB, NCHW
        out = self.session.run(None, {self.input_name: np.ascontiguousarray(x)})[0]
        return decode_yolo_pose(out, scale, pad, self.conf_thres)


# Preprocessing the published OpenMMLab ONNX files were trained with (their pipeline.json).
_RGB_MEAN = np.array([123.675, 116.28, 103.53], np.float32)
_RGB_STD = np.array([58.395, 57.12, 57.375], np.float32)
_BOX_PADDING = 1.25  # RTMPose sees the person box enlarged by this factor
_SIMCC_SPLIT = 2.0  # SimCC bins per input pixel


def crop_matrix(box: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    """2×3 affine matrix from image pixels to a (width, height) crop around `box`, aspect ratio kept."""
    w, h = size
    bw, bh = (box[2:4] - box[0:2]) * _BOX_PADDING
    scale = min(w / max(bw, 1e-6), h / max(bh, 1e-6))
    cx, cy = (box[0:2] + box[2:4]) / 2
    return np.array([[scale, 0.0, w / 2 - scale * cx], [0.0, scale, h / 2 - scale * cy]])


def decode_simcc(simcc_x: np.ndarray, simcc_y: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    """SimCC scores of one person ([17, bins] per axis) → [17, 3] keypoints in image pixels.

    Confidence is the weaker of the two axis peaks, floored at 0. It is a raw SimCC peak, not a
    probability, so it is not on the same scale as YOLO's keypoint confidence.
    """
    xy = np.column_stack([simcc_x.argmax(1), simcc_y.argmax(1)]) / _SIMCC_SPLIT
    conf = np.maximum(np.minimum(simcc_x.max(1), simcc_y.max(1)), 0.0)
    return np.column_stack([(xy - matrix[:, 2]) / matrix[0, 0], conf]).astype(np.float64)


class RtmPose:
    """RTMDet person detector + RTMPose, both as OpenMMLab ONNX exports (17 COCO keypoints)."""

    def __init__(self, pose_path: str | Path, det_path: str | Path, conf_thres: float = 0.3):
        self.det, self.pose = _onnx_session(det_path), _onnx_session(pose_path)
        self.det_size = int(self.det.get_inputs()[0].shape[2])
        h, w = self.pose.get_inputs()[0].shape[2:]
        self.pose_size, self.conf_thres = (int(w), int(h)), conf_thres

    def _people(self, image: np.ndarray) -> np.ndarray:
        """[N, 5] = x1 y1 x2 y2 score of each person, in image pixels."""
        import cv2

        h, w = image.shape[:2]
        scale = self.det_size / max(h, w)
        nw, nh = round(w * scale), round(h * scale)
        padded = np.full((self.det_size, self.det_size, 3), 114, np.uint8)  # image sits top-left
        padded[:nh, :nw] = cv2.resize(image, (nw, nh), interpolation=cv2.INTER_LINEAR)
        x = (padded.astype(np.float32) - _RGB_MEAN[::-1]) / _RGB_STD[::-1]  # this model takes BGR
        dets, labels = self.det.run(None, {self.det.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})
        people = dets[0][(labels[0] == 0) & (dets[0][:, 4] >= self.conf_thres)].astype(np.float64)
        people[:, :4] = np.clip(people[:, :4] / scale, 0, [w, h, w, h])
        return people

    def __call__(self, image: np.ndarray) -> list[Detection]:
        import cv2

        people = self._people(image)
        if len(people) == 0:
            return []
        matrices = [crop_matrix(p[:4], self.pose_size) for p in people]
        crops = np.stack([cv2.warpAffine(image, m, self.pose_size) for m in matrices])
        x = (crops[..., ::-1].astype(np.float32) - _RGB_MEAN) / _RGB_STD  # BGR→RGB
        xs, ys = self.pose.run(None, {self.pose.get_inputs()[0].name: x.transpose(0, 3, 1, 2)})
        return [
            Detection(p[:4], decode_simcc(sx, sy, m), float(p[4]))
            for p, sx, sy, m in zip(people, xs, ys, matrices, strict=True)
        ]
