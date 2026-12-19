"""Stage ②: pose adapters. Each turns an image into Detections (box + 17 COCO keypoints).

`PoseEstimator` is the seam: the Scorer never sees an image. UltralyticsPose runs the fine-tuned
YOLO26-pose weights with ByteTrack (training box, tests, quick demos); OnnxPose runs the exported
model with onnxruntime only (re-scoring Lambda, no torch).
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


class OnnxPose:
    def __init__(self, path: str | Path, imgsz: int = 640, conf_thres: float = 0.25):
        try:
            import onnxruntime as ort
        except ImportError as e:
            raise ModelError("onnxruntime is not installed: pip install 'ippt[serve]'") from e
        if not Path(path).exists():
            raise ModelError(f"pose model not found: {path}")
        self.session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        self.imgsz, self.conf_thres = imgsz, conf_thres

    def __call__(self, image: np.ndarray) -> list[Detection]:
        boxed, scale, pad = letterbox(image, self.imgsz)
        x = boxed[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255.0  # BGR→RGB, NCHW
        out = self.session.run(None, {self.input_name: np.ascontiguousarray(x)})[0]
        return decode_yolo_pose(out, scale, pad, self.conf_thres)
