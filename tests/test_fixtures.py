"""Parity fixtures: Python is the source of truth; the TypeScript port must reproduce `expected`."""

import functools
import importlib.util
import json
from pathlib import Path

import pytest

from ippt.common.config import default_rulebook, default_scoring
from ippt.common.keypoints import Frame
from ippt.scoring.scorer import Scorer
from ippt.scoring.segmenter import ThresholdPhaseModel

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("make_fixtures", ROOT / "scripts" / "make_fixtures.py")
make_fixtures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(make_fixtures)

FIXTURES = ROOT / "tests" / "fixtures"
WEB_FIXTURES = ROOT / "web" / "src" / "core" / "__fixtures__"
build = functools.cache(make_fixtures.build)  # building all 8 Attempts is the slow part
NAMES = [p.stem for p in sorted(FIXTURES.glob("*.json"))]


def test_builds_about_eight_named_fixtures():
    built = build()
    assert 7 <= len(built) <= 10
    required = {"pushup_mixed", "pushup_facing_left", "pushup_walker", "pushup_half_rep", "situp_mixed"}
    assert required <= set(built)


@pytest.mark.parametrize("name", NAMES)
def test_fixture_on_disk_is_current_and_scores_to_expected(name):
    on_disk = json.loads((FIXTURES / f"{name}.json").read_text())
    assert on_disk == build()[name], "stale fixture: run `make fixtures`"
    cfg = default_scoring().model_copy(update=on_disk["scoring_overrides"])
    scorer = Scorer(on_disk["station"], ThresholdPhaseModel(on_disk["station"], cfg), default_rulebook(), cfg)
    for f in on_disk["frames"]:
        scorer.process(Frame.from_dict(f))
    assert scorer.finish(on_disk["age"]).to_dict() == on_disk["expected"]


def test_fixtures_exist():
    assert NAMES, "no fixtures generated"


def test_web_core_data_files_are_current():
    data = make_fixtures.web_core_data()
    assert {"rulebook.json", "scoring.json", "setup_check.json", "push_up.json", "sit_up.json"} == set(data)
    for name, content in data.items():
        on_disk = json.loads((ROOT / "web" / "src" / "core" / "data" / name).read_text())
        assert on_disk == content, f"stale web/src/core/data/{name}: run `make fixtures`"


def test_onnx_pose_tensor_fixture_is_current():
    expected = make_fixtures.onnx_pose_fixture()
    path = ROOT / "web" / "src" / "worker" / "__fixtures__" / "onnx_pose_tensor.json"
    on_disk = json.loads(path.read_text())
    assert on_disk == expected, "stale onnx_pose_tensor.json: run `make fixtures`"
    assert len(expected["expected"]) == 2  # two people above the score threshold, one below


def test_web_fixtures_are_byte_identical_to_python_fixtures():
    py, web = (
        {p.name: p.read_bytes() for p in FIXTURES.glob("*.json")},
        {p.name: p.read_bytes() for p in WEB_FIXTURES.glob("*.json")},
    )
    assert py == web, "fixture dirs differ: run `make fixtures`"
