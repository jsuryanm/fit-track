"""Write Python→TypeScript parity fixtures: synthetic Attempt frames plus the AttemptResult the
Python Scorer produces for them. The TS Scorer must reproduce `expected` exactly (Task 18).

Run `make fixtures` after changing the Scorer, rules, thresholds or synth generator.
"""

import json
from pathlib import Path

import numpy as np

from ippt.common.config import default_rulebook, default_scoring, default_setup_check
from ippt.common.keypoints import Frame
from ippt.data.synth import RepSpec, synth_attempt
from ippt.inference.pose import decode_yolo_pose
from ippt.scoring.points import load_table
from ippt.scoring.scorer import Scorer
from ippt.scoring.segmenter import ThresholdPhaseModel

ROOT = Path(__file__).resolve().parents[1]
OUT_DIRS = [ROOT / "tests" / "fixtures", ROOT / "web" / "src" / "core" / "__fixtures__"]

CLEAN = RepSpec(None)
MIXED = [CLEAN] * 4 + [RepSpec("P1")] + [CLEAN] * 4 + [RepSpec("P3")]
SITUP_MIXED = [CLEAN] * 4 + [RepSpec("S1")] + [CLEAN] * 2 + [RepSpec("S2")]

# name → (station, synth kwargs, reps, scoring overrides, age)
CASES = {
    "pushup_clean": ("push_up", {}, [CLEAN] * 5, {}, 22),
    "pushup_mixed": ("push_up", {}, MIXED, {}, 22),
    "pushup_facing_left": ("push_up", {"facing": "left"}, MIXED, {}, 22),
    "pushup_walker": ("push_up", {"extra_person": True}, MIXED, {}, 22),
    "pushup_half_rep": ("push_up", {}, [CLEAN, CLEAN, RepSpec(None, depth=0.5), CLEAN], {}, 30),
    "pushup_low_conf": ("push_up", {"low_conf_reps": {1}}, [CLEAN] * 3, {}, 22),
    "pushup_time_up": ("push_up", {}, [CLEAN] * 5, {"attempt_s": 6.7}, 22),
    "situp_mixed": ("sit_up", {}, SITUP_MIXED, {}, 22),
}


def build() -> dict[str, dict]:
    out = {}
    for name, (station, kw, reps, overrides, age) in CASES.items():
        frames = [f.to_dict() for f in synth_attempt(station, reps, **kw)]
        cfg = default_scoring().model_copy(update=overrides)
        scorer = Scorer(station, ThresholdPhaseModel(station, cfg), default_rulebook(), cfg)
        for f in frames:  # score the rounded frames: that is what the TS port will read
            scorer.process(Frame.from_dict(f))
        out[name] = {
            "name": name,
            "station": station,
            "age": age,
            "scoring_overrides": overrides,
            "frames": frames,
            "expected": scorer.finish(age).to_dict(),
        }
    return out


def web_core_data() -> dict[str, dict]:
    """Config and points tables for the TypeScript port, as JSON (one source of truth: the Python files)."""
    return {
        "rulebook.json": default_rulebook().model_dump(mode="json"),
        "scoring.json": default_scoring().model_dump(mode="json"),
        "setup_check.json": default_setup_check().model_dump(mode="json"),
        "push_up.json": load_table("push_up"),
        "sit_up.json": load_table("sit_up"),
    }


def onnx_pose_fixture() -> dict:
    """A hand-built YOLO26-pose output [1, 6, 57] and what the Python decoder makes of it (Task 11 → 19)."""
    rng = np.random.default_rng(0)
    out = np.zeros((1, 6, 57), np.float32)
    rows = [((100, 240, 300, 400), 0.9), ((320, 150, 420, 500), 0.6), ((0, 0, 10, 10), 0.1)]
    for row, (box, score) in enumerate(rows):
        out[0, row, :4], out[0, row, 4] = box, score
        kp = np.column_stack(
            [rng.uniform(box[0], box[2], 17), rng.uniform(box[1], box[3], 17), rng.uniform(0.3, 1, 17)]
        )
        out[0, row, 6:] = kp.reshape(-1)
    scale, pad = 0.5, (0, 140)
    dets = decode_yolo_pose(out, scale, pad, 0.25)
    return {
        "shape": list(out.shape),
        "data": [round(float(v), 4) for v in out.reshape(-1)],
        "scale": scale,
        "pad": list(pad),
        "conf_thres": 0.25,
        "expected": [
            {"box": d.box.tolist(), "keypoints": d.keypoints.tolist(), "score": d.score} for d in dets
        ],
    }


def main() -> None:
    pose_dir = ROOT / "web" / "src" / "worker" / "__fixtures__"
    pose_dir.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(onnx_pose_fixture(), separators=(",", ":"))
    (pose_dir / "onnx_pose_tensor.json").write_text(payload + "\n")
    data_dir = ROOT / "web" / "src" / "core" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for name, content in web_core_data().items():
        (data_dir / name).write_text(json.dumps(content, indent=1) + "\n")
    for d in OUT_DIRS:
        d.mkdir(parents=True, exist_ok=True)
        for name, fixture in build().items():
            (d / f"{name}.json").write_text(json.dumps(fixture, separators=(",", ":")) + "\n")
    print(f"wrote {len(CASES)} fixtures to {', '.join(str(d.relative_to(ROOT)) for d in OUT_DIRS)}")


if __name__ == "__main__":
    main()
