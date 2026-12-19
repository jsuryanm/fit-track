"""Typed configs loaded from configs/*.yaml. A bad file fails at load time, naming the field."""

from pathlib import Path
from typing import Literal, TypeVar

import yaml
from pydantic import BaseModel, ValidationError, field_validator, model_validator

from ippt.common.exceptions import ConfigError
from ippt.scoring.features import FEATURE_NAMES

Station = Literal["push_up", "sit_up"]
STATIONS: tuple[Station, ...] = ("push_up", "sit_up")


class Rule(BaseModel):
    """A Rep fails this rule when the feature measured `at` the given moment satisfies `op value`."""

    code: str
    reason: str
    feature: str
    at: Literal["top", "bottom", "any"]
    op: Literal["lt", "gt", "outside"]
    value: float | tuple[float, float]

    @field_validator("feature")
    @classmethod
    def _known_feature(cls, v: str) -> str:
        if v not in FEATURE_NAMES:
            raise ValueError(f"unknown feature {v!r}; expected one of {FEATURE_NAMES}")
        return v

    @model_validator(mode="after")
    def _value_matches_op(self) -> "Rule":
        if (self.op == "outside") != isinstance(self.value, tuple):
            raise ValueError("op 'outside' needs a [low, high] pair; 'lt'/'gt' need one number")
        return self

    def fails(self, measured: float) -> bool:
        if self.op == "lt":
            return measured < self.value  # type: ignore[operator]
        if self.op == "gt":
            return measured > self.value  # type: ignore[operator]
        low, high = self.value  # type: ignore[misc]
        return measured < low or measured > high


class Rulebook(BaseModel):
    push_up: list[Rule]
    sit_up: list[Rule]

    def for_station(self, station: Station) -> list[Rule]:
        return self.push_up if station == "push_up" else self.sit_up


class SetupCheckConfig(BaseModel):
    min_conf: float = 0.5
    hold_s: float = 2.0
    other_person_max_area_ratio: float = 0.5  # others must be smaller than this × Subject's box
    max_shoulder_sep: float = 0.6  # L-R shoulder distance / torso: 0 side-on, ~0.5 at 45°
    max_start_torso_angle: float = 30.0  # body roughly horizontal in the start position
    max_motion: float = 0.02  # box-centre movement over the hold window, as a fraction of frame


class DriveRef(BaseModel):
    """The feature that drives a Station's movement, and its value at the top and bottom of a normal Rep."""

    feature: str
    top: float
    bottom: float

    @field_validator("feature")
    @classmethod
    def _known_feature(cls, v: str) -> str:
        if v not in FEATURE_NAMES:
            raise ValueError(f"unknown feature {v!r}; expected one of {FEATURE_NAMES}")
        return v


class ScoringConfig(BaseModel):
    attempt_s: float = 60.0
    min_phase_frames: int = 3
    subject_lost_s: float = 1.0
    window_s: float = 1.0
    min_conf: float = 0.5
    unclear_frac: float = 0.5  # Rep is "unclear" when more than this share of frames is low-confidence
    # No defaults below: configs/scoring.yaml is the only place these numbers live.
    drive: dict[Station, DriveRef]
    top_below: float
    bottom_above: float
    move_eps: float
    phase_window_frames: int
    settle_frac: float
    iou_min: float
    judge_threshold: float
    half_rep_reason: dict[Station, str]

    @model_validator(mode="after")
    def _every_station(self) -> "ScoringConfig":
        for name in ("drive", "half_rep_reason"):
            if set(getattr(self, name)) != set(STATIONS):
                raise ValueError(f"{name} needs an entry for each Station: {STATIONS}")
        return self

    @property
    def settle_ms(self) -> float:
        return self.window_s * 1000 * self.settle_frac


M = TypeVar("M", bound=BaseModel)


def load_yaml(path: str | Path, model_cls: type[M]) -> M:
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text())
    except OSError as e:
        raise ConfigError(f"can't read {path}: {e}") from e
    except yaml.YAMLError as e:
        raise ConfigError(f"{path} isn't valid YAML: {e}") from e
    try:
        return model_cls.model_validate(data)
    except ValidationError as e:
        raise ConfigError(f"{path}: {e}") from e


CONFIG_DIR = Path(__file__).resolve().parents[3] / "configs"


def default_rulebook() -> Rulebook:
    return load_yaml(CONFIG_DIR / "rulebook.yaml", Rulebook)


def default_scoring() -> ScoringConfig:
    return load_yaml(CONFIG_DIR / "scoring.yaml", ScoringConfig)


def default_setup_check() -> SetupCheckConfig:
    return load_yaml(CONFIG_DIR / "setup_check.yaml", SetupCheckConfig)
