"""Per-frame pose data: COCO-17 keypoint indices, a Detection, and a Frame."""

from dataclasses import dataclass, field

import numpy as np


class KP:
    """COCO-17 keypoint indices."""

    NOSE, L_EYE, R_EYE, L_EAR, R_EAR = 0, 1, 2, 3, 4
    L_SHOULDER, R_SHOULDER, L_ELBOW, R_ELBOW, L_WRIST, R_WRIST = 5, 6, 7, 8, 9, 10
    L_HIP, R_HIP, L_KNEE, R_KNEE, L_ANKLE, R_ANKLE = 11, 12, 13, 14, 15, 16
    LR_PAIRS = ((1, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11, 12), (13, 14), (15, 16))


@dataclass
class Detection:
    """One person in one frame. Coordinates are pixels or normalised; only ratios are used."""

    box: np.ndarray  # [x1, y1, x2, y2]
    keypoints: np.ndarray  # [17, 3] = x, y, confidence
    score: float = 1.0
    track_id: int | None = None

    @property
    def area(self) -> float:
        return float(max(0.0, self.box[2] - self.box[0]) * max(0.0, self.box[3] - self.box[1]))


@dataclass
class Frame:
    t_ms: int
    detections: list[Detection] = field(default_factory=list)
    width: float = 1.0
    height: float = 1.0

    def to_dict(self) -> dict:
        return {
            "t_ms": self.t_ms,
            "width": self.width,
            "height": self.height,
            "detections": [
                {
                    "box": [round(float(v), 4) for v in d.box],
                    "keypoints": [[round(float(v), 4) for v in row] for row in d.keypoints],
                    "score": round(float(d.score), 4),
                    "track_id": d.track_id,
                }
                for d in self.detections
            ],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Frame":
        dets = [
            Detection(np.array(x["box"]), np.array(x["keypoints"]), x["score"], x["track_id"])
            for x in d["detections"]
        ]
        return cls(d["t_ms"], dets, d["width"], d["height"])
