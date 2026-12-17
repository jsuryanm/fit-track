"""Stage ④: find where each Rep starts and ends.

A PhaseModel labels the latest frame with one of four phases from the recent feature history.
RepSegmenter turns that phase stream into Rep spans: debounces short flickers, then emits a
span when the Subject finishes coming back up. Half-Reps that never reach the bottom are still
emitted (reached_bottom=False), so the judge can call them No-counts rather than ignoring them.
"""

from dataclasses import dataclass
from typing import Protocol

import numpy as np

from ippt.config import Station
from ippt.features import FEATURE_NAMES

PHASES = ("top", "going_down", "bottom", "going_up")

_F = {n: i for i, n in enumerate(FEATURE_NAMES)}
# Driving feature per Station, with its value at the top and the bottom of a normal Rep.
_DRIVE = {"push_up": ("elbow_angle", 178.0, 70.0), "sit_up": ("torso_floor_angle", 4.0, 82.0)}
_TOP_BELOW, _BOTTOM_ABOVE = 0.35, 0.75  # thresholds on depth p: 0 = top, 1 = bottom
_MOVE_EPS = 0.03  # smallest change in p that counts as movement


class PhaseModel(Protocol):
    def predict(self, window: np.ndarray) -> str:
        """Phase of the last frame of `window` ([T, len(FEATURE_NAMES)])."""
        ...


class ThresholdPhaseModel:
    """Baseline phase model: depth of the driving joint plus the direction it is moving."""

    def __init__(self, station: Station):
        self.col, self.top_ref, self.bottom_ref = _DRIVE[station]

    def _depth(self, x: np.ndarray) -> np.ndarray:
        p = (x - self.top_ref) / (self.bottom_ref - self.top_ref)
        return np.clip(p, 0.0, 1.0)

    def predict(self, window: np.ndarray) -> str:
        p = self._depth(window[-45:, _F[self.col]])
        if p[-1] < _TOP_BELOW:
            return "top"
        if p[-1] > _BOTTOM_ABOVE:
            return "bottom"
        moved = np.nonzero(np.abs(p - p[-1]) > _MOVE_EPS)[0]
        if len(moved) == 0:
            return "going_down"
        return "going_down" if p[-1] > p[moved[-1]] else "going_up"


@dataclass
class RepSpan:
    start_ms: int
    end_ms: int
    start_idx: int
    end_idx: int
    reached_bottom: bool


class RepSegmenter:
    def __init__(self, station: Station, min_phase_frames: int = 3):
        self.station = station
        self.min_phase_frames = min_phase_frames
        self._idx = -1
        self._phase = "top"
        self._cand: str | None = None
        self._cand_n = 0
        self._start: tuple[int, int] | None = None  # (t_ms, idx) of the first going_down frame
        self._last_up: tuple[int, int] | None = None  # (t_ms, idx) of the latest going_up frame
        self._bottom = False
        self._last_top: tuple[int, int] = (0, 0)  # latest frame seen in the start position

    def update(self, t_ms: int, phase: str) -> RepSpan | None:
        """Feed the next frame's phase. Returns a RepSpan when a Rep has just finished."""
        self._idx += 1
        if phase == "top":
            self._last_top = (t_ms, self._idx)
        if phase == self._phase:
            self._cand, self._cand_n = None, 0
        else:
            self._cand_n = self._cand_n + 1 if phase == self._cand else 1
            self._cand = phase
            if self._cand_n >= self.min_phase_frames:
                return self._enter(phase, t_ms)
            return None
        return self._note(t_ms)

    def _note(self, t_ms: int) -> None:
        if self._phase == "going_up" and self._start is not None:
            self._last_up = (t_ms, self._idx)
        return None

    def _enter(self, phase: str, t_ms: int) -> RepSpan | None:
        span = None
        if self._start is not None and self._last_up is not None and self._phase == "going_up":
            span = RepSpan(self._start[0], self._last_up[0], self._start[1], self._last_up[1], self._bottom)
            self._start, self._last_up, self._bottom = None, None, False
        self._phase, self._cand, self._cand_n = phase, None, 0
        if phase == "going_down" and self._start is None:
            self._start = self._last_top  # the Rep begins where the Subject left the start position
        if phase == "bottom":
            self._bottom = True
            if self._start is None:  # entered bottom without a seen descent
                self._start = self._last_top
        if phase == "going_up":
            self._last_up = (t_ms, self._idx)
        if phase == "top" and self._start is not None and span is None:
            self._start, self._last_up, self._bottom = None, None, False  # never came back up: drop
        return span


def settle_end(station: Station, feats: np.ndarray, times: list[int], span: RepSpan, window_ms: float) -> int:
    """Frame index where the Rep really ends: the Subject's return to the start position.

    The phase model reports "top" while the driving joint is still part-way back, so the span ends
    early. The judge reads the top of the Rep, so the end moves to the frame (within `window_ms`
    after the span) where the driving joint is closest to its start-position value. The start is
    left alone: the Rep's top is where it ends, and the frames before it belong to the previous Rep.
    """
    col, top_ref, _ = _DRIVE[station]
    hi = span.end_idx
    while hi < len(feats) - 1 and times[hi + 1] - times[span.end_idx] <= window_ms:
        hi += 1
    dist = np.abs(feats[span.end_idx : hi + 1, _F[col]] - top_ref)
    return span.end_idx + int(np.argmin(dist))
