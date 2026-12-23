"""Compare pose models on the same Attempt Clips with the same Scorer (ADR 0005).

`python -m ippt.eval.compare --clips clips.csv --out metrics/compare.json` prints a Markdown table.
clips.csv columns: video (relative to the csv), station, reps (every Rep, Valid Reps and No-counts
together) and optionally valid_reps. Add `--yolo-data DIR` for PCK@0.1 on a labelled test split.
"""

import argparse
import csv
import json
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
from pydantic import BaseModel, model_validator

from ippt.common.config import (
    CONFIG_DIR,
    STATIONS,
    ScoringConfig,
    Station,
    default_rulebook,
    default_scoring,
    load_yaml,
)
from ippt.common.exceptions import DataError
from ippt.common.keypoints import Detection
from ippt.eval.metrics import count_mae, obo
from ippt.eval.run import evaluate_pose_pck, load_yolo_pose_samples
from ippt.inference.pose import OnnxPose, PoseEstimator, RtmPose
from ippt.inference.video import score_video
from ippt.scoring.scorer import Scorer
from ippt.scoring.segmenter import ThresholdPhaseModel


class ModelSpec(BaseModel):
    name: str
    kind: Literal["yolo", "rtmpose"]
    pose: str
    detector: str | None = None
    min_conf: float

    @model_validator(mode="after")
    def _detector_matches_kind(self) -> "ModelSpec":
        if (self.kind == "rtmpose") != (self.detector is not None):
            raise ValueError("kind 'rtmpose' needs a detector; kind 'yolo' takes none")
        return self

    def load(self) -> PoseEstimator:
        return OnnxPose(self.pose) if self.detector is None else RtmPose(self.pose, self.detector)

    @property
    def size_mb(self) -> float:
        return sum(Path(p).stat().st_size for p in (self.pose, self.detector) if p) / 1e6


class CompareConfig(BaseModel):
    models: list[ModelSpec]


@dataclass
class LabelledClip:
    path: Path
    station: Station
    reps: int
    valid_reps: int | None = None


def load_clips(path: str | Path) -> list[LabelledClip]:
    path, clips = Path(path), []
    with open(path, newline="") as f:
        for n, row in enumerate(csv.DictReader(f), start=2):
            station = next((s for s in STATIONS if s == row.get("station")), None)
            if station is None:
                raise DataError(f"{path}:{n}: station must be one of {STATIONS}, got {row.get('station')!r}")
            try:
                valid = row.get("valid_reps")
                clips.append(
                    LabelledClip(
                        path.parent / row["video"], station, int(row["reps"]), int(valid) if valid else None
                    )
                )
            except (KeyError, TypeError, ValueError) as e:
                raise DataError(f"{path}:{n}: needs video, station and a whole number of reps") from e
    if not clips:
        raise DataError(f"no clips in {path}")
    return clips


class PoseMeter:
    """Wraps a PoseEstimator; records time per frame, frames with nobody, and limb-joint confidence."""

    def __init__(self, pose: PoseEstimator):
        self.pose = pose
        self.ms: list[float] = []
        self.missed = 0
        self.conf: list[float] = []

    def __call__(self, image: np.ndarray) -> list[Detection]:
        start = time.perf_counter()
        dets = self.pose(image)
        self.ms.append((time.perf_counter() - start) * 1000)
        if dets:
            self.conf.append(float(max(dets, key=lambda d: d.area).keypoints[5:, 2].mean()))
        else:
            self.missed += 1
        return dets


def compare_model(
    clips: list[LabelledClip], pose: PoseEstimator, cfg: ScoringConfig, sample_fps: float = 15
) -> dict:
    """Counting, judging and speed numbers for one pose model. Counting uses all Reps, not just Valid ones."""
    meter, rulebook = PoseMeter(pose), default_rulebook()
    rows: list[dict] = []
    unclear = 0

    def scorer_for(station: Station) -> Callable[[], Scorer]:
        return lambda: Scorer(station, ThresholdPhaseModel(station, cfg), rulebook, cfg)

    for clip in clips:
        r = score_video(clip.path, clip.station, meter, scorer_for(clip.station), sample_fps)
        unclear += r.unclear_reps
        rows.append(
            {
                "video": clip.path.name,
                "station": clip.station,
                "true_reps": clip.reps,
                "reps": len(r.reps),
                "true_valid_reps": clip.valid_reps,
                "valid_reps": r.valid_reps,
                "no_counts": r.no_counts,
                "unclear_reps": r.unclear_reps,
            }
        )
    if not meter.ms:
        raise DataError("no frames could be read from the clips")
    pred, truth = np.array([r["reps"] for r in rows]), np.array([r["true_reps"] for r in rows])
    judged = [(r["valid_reps"], r["true_valid_reps"]) for r in rows if r["true_valid_reps"] is not None]
    ms = float(np.median(meter.ms))
    return {
        "count_mae": count_mae(pred, truth),
        "obo": obo(pred, truth),
        "valid_rep_mae": count_mae(*np.array(judged).T) if judged else None,
        "unclear_pct": 100 * unclear / max(1, int(pred.sum())),
        "missed_frames_pct": 100 * meter.missed / len(meter.ms),
        "mean_conf": float(np.mean(meter.conf)) if meter.conf else None,
        "ms_per_frame": ms,
        "fps": 1000 / ms,
        "clips": rows,
    }


COLUMNS = {
    "pck": "PCK@0.1 %",
    "count_mae": "Count MAE",
    "obo": "OBO",
    "valid_rep_mae": "Valid Rep MAE",
    "unclear_pct": "Unclear Reps %",
    "missed_frames_pct": "Frames with nobody %",
    "mean_conf": "Mean limb confidence (own scale, do not compare)",
    "ms_per_frame": "ms/frame (median)",
    "fps": "fps (this machine, CPU)",
    "size_mb": "Size MB",
}


def markdown(results: dict[str, dict]) -> str:
    lines = ["| Metric | " + " | ".join(results) + " |", "|---" * (len(results) + 1) + "|"]
    for key, title in COLUMNS.items():
        values = [r.get(key) for r in results.values()]
        lines.append(f"| {title} | " + " | ".join("n/a" if v is None else f"{v:.2f}" for v in values) + " |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Compare pose models on the same Attempt Clips")
    p.add_argument("--clips", required=True, help="csv: video, station, reps[, valid_reps]")
    p.add_argument("--config", default=str(CONFIG_DIR / "compare.yaml"))
    p.add_argument("--yolo-data", help="YOLO-pose dataset dir with a test split, for PCK@0.1")
    p.add_argument("--sample-fps", type=float, default=15)
    p.add_argument("--out", required=True)
    args = p.parse_args(argv)

    clips, scoring = load_clips(args.clips), default_scoring()
    samples = load_yolo_pose_samples(args.yolo_data) if args.yolo_data else None
    results: dict[str, dict] = {}
    for spec in load_yaml(args.config, CompareConfig).models:
        pose, cfg = spec.load(), scoring.model_copy(update={"min_conf": spec.min_conf})
        row = compare_model(clips, pose, cfg, args.sample_fps)
        row |= {"size_mb": spec.size_mb, "min_conf": spec.min_conf}
        if samples is not None:
            row["pck"] = evaluate_pose_pck(pose, samples)
        results[spec.name] = row
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=1))
    print(markdown(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
