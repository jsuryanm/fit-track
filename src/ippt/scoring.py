"""The Scorer: the one deep module. Frames in, Valid Reps and Station Points out.

Interface: `process(frame) -> FrameUpdate` while the Attempt runs, `finish(age) -> AttemptResult`
at the end. Behind it: Subject Lock (③), features, phase model + Rep segmenter (④), rules judge
(⑤), optional learned judge in shadow mode, and points (⑦). Pose (②) stays outside as its own
seam: the Scorer takes Frames of Detections, so server and tests feed it the same way.
"""

from dataclasses import asdict, dataclass, field

import numpy as np

from ippt.config import Rulebook, ScoringConfig, Station
from ippt.features import frame_features
from ippt.judge import LearnedJudge, RepVerdict, judge_rep
from ippt.keypoints import Frame
from ippt.points import station_points
from ippt.segmenter import PhaseModel, RepSegmenter, RepSpan, settle_end
from ippt.tracking import SubjectLock

# A Rep that never reached the bottom is a No-count for this reason (SPEC §5: depth).
HALF_REP_REASON = {"push_up": "P2", "sit_up": "S1"}


@dataclass
class RepResult:
    index: int  # 0-based position in the Attempt
    start_ms: int
    end_ms: int
    verdict: RepVerdict
    shadow: RepVerdict | None = None


@dataclass
class FrameUpdate:
    count: int
    last_rep: RepResult | None
    subject_found: bool


@dataclass
class AttemptResult:
    station: Station
    valid_reps: int
    no_counts: int
    unclear_reps: int
    reps: list[RepResult] = field(default_factory=list)
    station_points: int | None = None
    reps_to_next: int | None = None
    lost_ms: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


class Scorer:
    def __init__(
        self,
        station: Station,
        phase_model: PhaseModel,
        rulebook: Rulebook,
        cfg: ScoringConfig,
        learned_judge: LearnedJudge | None = None,
    ):
        self.station, self.phase_model, self.rulebook, self.cfg = station, phase_model, rulebook, cfg
        self.learned_judge = learned_judge
        self._lock = SubjectLock(cfg.subject_lost_s)
        self._segmenter = RepSegmenter(station, cfg.min_phase_frames)
        self._locked = False
        self._t0: int | None = None
        self._times: list[int] = []
        self._feats: list[np.ndarray] = []
        self._reps: list[RepResult] = []
        self._pending: RepSpan | None = None  # closed Rep waiting for the Subject to settle at the top
        self._settle_ms = cfg.window_s * 1000 / 4

    @property
    def count(self) -> int:
        return sum(r.verdict.result == "valid" for r in self._reps)

    def process(self, frame: Frame) -> FrameUpdate:
        if self._t0 is None:
            self._t0 = frame.t_ms  # the Attempt clock starts at the first frame
        if frame.t_ms - self._t0 > self.cfg.attempt_s * 1000:
            return FrameUpdate(self.count, None, True)  # time's up: later frames are ignored
        if not self._locked:
            self._locked = self._lock.lock(frame)
            if not self._locked:
                return FrameUpdate(self.count, None, False)
        det = self._lock.update(frame)
        if det is None:
            return FrameUpdate(self.count, None, False)

        self._times.append(frame.t_ms)
        self._feats.append(frame_features(det.keypoints))
        feats = np.array(self._feats[self._window_start(frame.t_ms) :])
        closed = None
        if (span := self._segmenter.update(frame.t_ms, self.phase_model.predict(feats))) is not None:
            closed = self._flush()  # a new Rep can only close after the previous one has
            self._pending = span
        if self._pending is not None and frame.t_ms - self._pending.end_ms >= self._settle_ms:
            closed = self._flush()
        return FrameUpdate(self.count, closed, True)

    def _flush(self) -> RepResult | None:
        span, self._pending = self._pending, None
        return self._close(span) if span is not None else None

    def finish(self, age: int | None) -> AttemptResult:
        """End the Attempt. A Rep still in progress at time-up is not counted."""
        self._flush()
        valid = self.count
        no_counts = sum(r.verdict.result == "no_count" for r in self._reps)
        unclear = sum(r.verdict.result == "unclear" for r in self._reps)
        points = nxt = None
        if age is not None:
            res = station_points(self.station, age, valid)
            points, nxt = res.points, res.reps_to_next
        return AttemptResult(
            self.station, valid, no_counts, unclear, list(self._reps), points, nxt, self._lock.lost_ms_total
        )

    def _window_start(self, t_ms: int) -> int:
        i = len(self._times) - 1
        while i > 0 and t_ms - self._times[i - 1] <= self.cfg.window_s * 1000:
            i -= 1
        return i

    def _close(self, span: RepSpan) -> RepResult:
        end = settle_end(self.station, np.array(self._feats), self._times, span, self._settle_ms)
        feats = np.array(self._feats[span.start_idx : end + 1])
        verdict = judge_rep(self.station, feats, self.rulebook, self.cfg.min_conf, self.cfg.unclear_frac)
        if not span.reached_bottom and verdict.result == "valid":
            verdict = RepVerdict("no_count", [HALF_REP_REASON[self.station]], verdict.measurements)
        shadow = self.learned_judge.judge(self.station, feats) if self.learned_judge else None
        rep = RepResult(len(self._reps), span.start_ms, self._times[end], verdict, shadow)
        self._reps.append(rep)
        return rep
