"""Stage ③: keep following the same person (the Subject) while others walk through the frame.

Two modes behind one interface: when detections carry a `track_id` (ByteTrack on the server)
the Subject is followed by id; otherwise by constant-velocity box prediction + IoU matching.
No appearance model, so the Subject is never re-identified after leaving the scene.
"""

import numpy as np

from ippt.common.config import ScoringConfig
from ippt.common.keypoints import Detection, Frame


def _iou(a: np.ndarray, b: np.ndarray) -> float:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return float(inter / union) if union > 0 else 0.0


class SubjectLock:
    def __init__(self, cfg: ScoringConfig):
        self.lost_ms = cfg.subject_lost_s * 1000
        self.iou_min = cfg.iou_min
        self.lost_ms_total = 0
        self._box: np.ndarray | None = None
        self._vel = np.zeros(4)  # box change per ms
        self._id: int | None = None
        self._t_seen = 0
        self._t_prev = 0

    def lock(self, frame: Frame) -> bool:
        """Pick the largest, most central person as the Subject."""
        if not frame.detections:
            return False

        def score(d: Detection) -> float:
            cx = (d.box[0] + d.box[2]) / 2 / frame.width
            return d.area * (1.0 - abs(cx - 0.5))

        best = max(frame.detections, key=score)
        self._box, self._id = best.box.copy(), best.track_id
        self._vel = np.zeros(4)
        self._t_seen = self._t_prev = frame.t_ms
        return True

    def update(self, frame: Frame) -> Detection | None:
        """The Subject's Detection in this frame, or None while they are out of view."""
        assert self._box is not None, "call lock() first"
        found = self._match(frame)
        if found is None:
            self.lost_ms_total += frame.t_ms - self._t_prev
        else:
            dt = max(1, frame.t_ms - self._t_seen)
            within = frame.t_ms - self._t_seen <= self.lost_ms
            self._vel = (found.box - self._box) / dt if within else np.zeros(4)
            self._box, self._id, self._t_seen = found.box.copy(), found.track_id, frame.t_ms
        self._t_prev = frame.t_ms
        return found

    def _predicted(self, t_ms: int) -> np.ndarray:
        assert self._box is not None, "call lock() first"
        gap = t_ms - self._t_seen
        return self._box + self._vel * gap if gap <= self.lost_ms else self._box

    def _match(self, frame: Frame) -> Detection | None:
        if self._id is not None:
            for d in frame.detections:
                if d.track_id == self._id:
                    return d
        pred = self._predicted(frame.t_ms)
        best, best_iou = None, self.iou_min
        for d in frame.detections:
            if (v := _iou(pred, d.box)) >= best_iou:
                best, best_iou = d, v
        return best
