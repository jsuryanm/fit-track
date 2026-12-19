from pathlib import Path

import pytest

from ippt.common.config import Rulebook, ScoringConfig, SetupCheckConfig, load_yaml
from ippt.common.exceptions import ConfigError

CONFIGS = Path(__file__).parents[1] / "configs"


def test_shipped_configs_load():
    rb = load_yaml(CONFIGS / "rulebook.yaml", Rulebook)
    assert {r.code for r in rb.push_up} == {"P1", "P2", "P3", "P4"}
    assert {r.code for r in rb.sit_up} == {"S1", "S2", "S3", "S4"}
    assert load_yaml(CONFIGS / "setup_check.yaml", SetupCheckConfig).min_conf == 0.5
    assert load_yaml(CONFIGS / "scoring.yaml", ScoringConfig).attempt_s == 60


def test_unknown_feature_rejected(tmp_path):
    bad = tmp_path / "rb.yaml"
    bad.write_text(
        "push_up:\n  - {code: P1, reason: No lockout, feature: elbow_angel, at: top, op: lt, value: 160}\n"
        "sit_up: []\n"
    )
    with pytest.raises(ConfigError, match="elbow_angel"):
        load_yaml(bad, Rulebook)


def test_outside_needs_pair(tmp_path):
    bad = tmp_path / "rb.yaml"
    bad.write_text(
        "push_up: []\n"
        "sit_up:\n  - {code: S4, reason: Knee angle wrong, feature: hip_knee_angle,"
        " at: any, op: outside, value: 90}\n"
    )
    with pytest.raises(ConfigError, match="outside"):
        load_yaml(bad, Rulebook)


def test_missing_file_is_config_error(tmp_path):
    with pytest.raises(ConfigError):
        load_yaml(tmp_path / "nope.yaml", Rulebook)
