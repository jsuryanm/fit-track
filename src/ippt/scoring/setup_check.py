"""Stage ①: can we score from this camera? (SPEC §5 ①)

Five checks run on the pose output while the Subject gets into the start position. `passed`
turns true once every check has held for `hold_s` in a row; until then `message` names the one
thing to fix (the first failing check, in the order below).
"""

from collections import deque
from dataclasses import dataclass

import numpy as np

from ippt.common.config import SetupCheckConfig, Station
from ippt.common.keypoints import KP, Detection, Frame

MESSAGES = {
    "one_person": "Make sure only you are in front of the camera",
    "whole_body": "Move the phone back — your feet/head are cut off",
    "angle": "Turn the phone so it sees you from the side",
    "low_camera": "Place the phone on the floor",
    "steady": "Rest the phone against something",
}

# Left/right joint pairs that must be visible on at least one side (the far side may be hidden).
_BODY_PAIRS = ((KP.L_SHOULDER, KP.R_SHOULDER), (KP.L_ELBOW, KP.R_ELBOW), (KP.L_WRIST, KP.R_WRIST),
               (KP.L_HIP, KP.R_HIP), (KP.L_KNEE, KP.R_KNEE), (KP.L_ANKLE, KP.R_ANKLE))


@dataclass
class SetupStatus:
    passed: bool
    message: str | None


class SetupChecker:
    def __init__(self, station: Station, cfg: SetupCheckConfig):
        self.station = station
        self.cfg = cfg
        self._streak_start: int | None = None
        self._centres: deque[tuple[int, np.ndarray]] = deque()

    def update(self, frame: Frame) -> SetupStatus:
        subject = max(frame.detections, key=lambda d: d.area, default=None)
        failed = self._first_failure(frame, subject)
        if failed is not None:
            self._streak_start = None  # the motion window keeps filling; only the hold restarts
            return SetupStatus(False, MESSAGES[failed])
        if self._streak_start is None:
            self._streak_start = frame.t_ms
        held = frame.t_ms - self._streak_start >= self.cfg.hold_s * 1000
        return SetupStatus(held, None)

    def _first_failure(self, frame: Frame, subject: Detection | None) -> str | None:
        if subject is None or any(
            d is not subject and d.area > self.cfg.other_person_max_area_ratio * subject.area
            for d in frame.detections
        ):
            return "one_person"
        kp = subject.keypoints
        if any(max(kp[a, 2], kp[b, 2]) < self.cfg.min_conf for a, b in _BODY_PAIRS):
            return "whole_body"
        torso = self._torso(kp, frame)
        if np.linalg.norm(torso) == 0:
            return "whole_body"
        sep = abs(kp[KP.L_SHOULDER, 0] - kp[KP.R_SHOULDER, 0]) * frame.width / np.linalg.norm(torso)
        if sep > self.cfg.max_shoulder_sep:
            return "angle"
        angle = np.degrees(np.arctan2(abs(torso[1]), abs(torso[0])))
        if angle > self.cfg.max_start_torso_angle:
            return "low_camera"
        return None if self._steady(frame, subject) else "steady"

    @staticmethod
    def _torso(kp: np.ndarray, frame: Frame) -> np.ndarray:
        """Shoulder-midpoint → hip-midpoint vector in pixels."""
        sh = kp[[KP.L_SHOULDER, KP.R_SHOULDER], :2].mean(axis=0)
        hip = kp[[KP.L_HIP, KP.R_HIP], :2].mean(axis=0)
        return (hip - sh) * np.array([frame.width, frame.height])

    def _steady(self, frame: Frame, subject: Detection) -> bool:
        centre = np.array([(subject.box[0] + subject.box[2]) / 2 / frame.width,
                           (subject.box[1] + subject.box[3]) / 2 / frame.height])
        self._centres.append((frame.t_ms, centre))
        while frame.t_ms - self._centres[0][0] > self.cfg.hold_s * 1000:
            self._centres.popleft()
        pts = np.array([c for _, c in self._centres])
        return float((pts.max(axis=0) - pts.min(axis=0)).max()) <= self.cfg.max_motion
