"""Stage ⑤: decide whether one Rep is a Valid Rep, a No-count (with reasons), or unclear.

The rules judge measures features at the Rep's top and bottom moments and checks them against
the Scoring Rulebook. A learned judge (v1.1) can run beside it in shadow mode through the
LearnedJudge protocol; see ADR 0003.
"""

from dataclasses import asdict, dataclass, field
from typing import Literal, Protocol

import numpy as np

from ippt.common.config import Rule, Rulebook, Station
from ippt.scoring.features import FEATURE_NAMES

Result = Literal["valid", "no_count", "unclear"]

_F = {name: i for i, name in enumerate(FEATURE_NAMES)}
# The feature that drives each Station's movement, and whether "top" is its max or its min.
_DRIVE = {"push_up": ("elbow_angle", "max"), "sit_up": ("torso_floor_angle", "min")}


@dataclass
class RepVerdict:
    result: Result
    reasons: list[str] = field(default_factory=list)
    measurements: dict[str, float] = field(default_factory=dict)
    judge: Literal["rules", "learned"] = "rules"

    def to_dict(self) -> dict:
        return asdict(self)


class LearnedJudge(Protocol):
    def judge(self, station: Station, feats: np.ndarray) -> RepVerdict: ...


def _measure(rule: Rule, feats: np.ndarray, top: int, bottom: int) -> float:
    col = feats[:, _F[rule.feature]]
    if rule.at == "top":
        return float(col[top])
    if rule.at == "bottom":
        return float(col[bottom])
    if rule.op == "lt":
        return float(col.min())
    if rule.op == "gt":
        return float(col.max())
    low, high = rule.value  # type: ignore[misc]
    lo, hi = float(col.min()), float(col.max())
    return lo if (low - lo) > (hi - high) else hi


def judge_rep(
    station: Station,
    feats: np.ndarray,
    rulebook: Rulebook,
    min_conf: float,
    unclear_frac: float,
) -> RepVerdict:
    """Judge one Rep from its per-frame features ([T, len(FEATURE_NAMES)]).

    Frames whose near-side joints are below `min_conf` are left out of every measurement; if
    more than `unclear_frac` of the Rep's frames are like that, the Rep is "unclear".
    """
    confident = feats[:, _F["conf_min"]] >= min_conf
    if len(feats) == 0 or (1.0 - confident.mean()) > unclear_frac:
        return RepVerdict(result="unclear")
    f = feats[confident]
    drive_name, top_is = _DRIVE[station]
    drive = f[:, _F[drive_name]]
    top, bottom = (int(drive.argmax()), int(drive.argmin()))
    if top_is == "min":
        top, bottom = bottom, top

    reasons: list[str] = []
    measurements: dict[str, float] = {}
    for rule in rulebook.for_station(station):
        value = _measure(rule, f, top, bottom)
        if rule.fails(value):
            if rule.code not in reasons:
                reasons.append(rule.code)
                measurements[rule.code] = round(value, 3)
        else:
            measurements.setdefault(rule.code, round(value, 3))
    return RepVerdict(result="no_count" if reasons else "valid", reasons=reasons, measurements=measurements)
