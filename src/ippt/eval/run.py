"""Evaluate a model: count error on RepCount clips, pose PCK, Subject Lock ID switches, re-score time.

`python -m ippt.eval.run --model best.pt --repcount CSV --videos DIR --yolo-data DIR --out metrics.json`
writes the candidate metrics that `ippt.eval.gate` checks. COCO mAP comes from Ultralytics `val` and is only
measured when `--coco-data` is given; browser fps is measured on a phone and merged into the JSON by hand.
"""

import argparse
import json
import sys
import time
from collections.abc import Callable
from pathlib import Path

import cv2
import numpy as np

from ippt.common.config import Station, default_rulebook, default_scoring
from ippt.common.exceptions import DataError
from ippt.common.keypoints import Detection, Frame
from ippt.data.repcount import load_repcount
from ippt.eval.metrics import count_mae, obo, pck
from ippt.inference.pose import PoseEstimator
from ippt.inference.video import score_video
from ippt.scoring.scorer import Scorer
from ippt.scoring.segmenter import ThresholdPhaseModel
from ippt.scoring.tracking import SubjectLock


def evaluate_counts(
    clips: list[tuple[Path, Station, int]],
    pose_factory: Callable[[], PoseEstimator],
    scorer_factory: Callable[[], Scorer],
    sample_fps: float = 15,
) -> dict[str, float]:
    """Count MAE, OBO and seconds to re-score a 60 s clip (scaled from the slowest clip)."""
    pred, gt, per_60s = [], [], []
    for path, station, truth in clips:
        start = time.perf_counter()
        result = score_video(path, station, pose_factory(), scorer_factory, sample_fps)
        elapsed = time.perf_counter() - start
        length_s = cv2.VideoCapture(str(path)).get(cv2.CAP_PROP_FRAME_COUNT) / (
            cv2.VideoCapture(str(path)).get(cv2.CAP_PROP_FPS) or 30
        )
        per_60s.append(elapsed / max(length_s, 1e-6) * 60)
        pred.append(result.valid_reps)
        gt.append(truth)
    return {
        "count_mae": count_mae(np.array(pred), np.array(gt)),
        "obo": obo(np.array(pred), np.array(gt)),
        "rescore_s_per_60s": float(max(per_60s)),
    }


def id_switches(frames: list[Frame], truth: Callable[[Frame], Detection]) -> int:
    """Frames where Subject Lock follows someone other than the true Subject (losing them is not a switch)."""
    lock, switches = SubjectLock(default_scoring()), 0
    if not lock.lock(frames[0]):
        return 0
    for f in frames:
        got = lock.update(f)
        if got is not None and not np.array_equal(got.keypoints, truth(f).keypoints):
            switches += 1
    return switches


def load_yolo_pose_samples(root: str | Path, split: str = "test") -> list[tuple[np.ndarray, np.ndarray]]:
    """(image, ground-truth keypoints [17, 3] in pixels) for each labelled image of a YOLO-pose split."""
    root, samples = Path(root), []
    for label in sorted((root / "labels" / split).glob("*.txt")):
        image = cv2.imread(str(next((root / "images" / split).glob(f"{label.stem}.*"))))
        if image is None:
            raise DataError(f"cannot read the image for {label}")
        h, w = image.shape[:2]
        parts = np.array(label.read_text().split()[5:], dtype=float).reshape(17, 3)
        samples.append((image, np.column_stack([parts[:, 0] * w, parts[:, 1] * h, parts[:, 2] > 0])))
    return samples


def evaluate_pose_pck(
    estimator: PoseEstimator, samples: list[tuple[np.ndarray, np.ndarray]], thr: float = 0.1
) -> float:
    """PCK@thr in percent; the largest detection is the Subject, a miss scores 0 for that image."""
    pred, gts, torsos = [], [], []
    for image, gt in samples:
        dets = estimator(image)
        kp = max(dets, key=lambda d: d.area).keypoints[:, :2] if dets else np.full((17, 2), -1e6)
        torso = np.linalg.norm(gt[[5, 6], :2].mean(0) - gt[[11, 12], :2].mean(0))
        pred.append(kp)
        gts.append(gt)
        torsos.append(max(torso, 1.0))
    return pck(np.array(pred), np.array(gts), np.array(torsos), thr)


def scorer_for(station: Station) -> Callable[[], Scorer]:
    cfg = default_scoring()
    return lambda: Scorer(station, ThresholdPhaseModel(station, cfg), default_rulebook(), cfg)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True, help="fine-tuned .pt or exported .onnx pose weights")
    p.add_argument("--repcount", help="RepCount annotation.csv (test split)")
    p.add_argument("--videos", help="directory with the RepCount videos")
    p.add_argument("--yolo-data", help="YOLO-pose dataset dir with a test split (floor-level)")
    p.add_argument("--coco-data", help="COCO-pose data.yaml for the forgetting check (needs ultralytics)")
    p.add_argument("--out", required=True)
    args = p.parse_args(argv)

    def make_pose() -> PoseEstimator:
        if args.model.endswith(".onnx"):
            from ippt.inference.pose import OnnxPose

            return OnnxPose(args.model)
        from ippt.inference.pose import UltralyticsPose

        return UltralyticsPose(args.model, track=True)

    out: dict = {}
    if args.repcount and args.videos:
        names: dict[str, Station] = {"push_up": "push_up", "situp": "sit_up"}
        clips: list[tuple[Path, Station, int]] = [
            (Path(args.videos) / c.video, names[c.cls], len(c.reps)) for c in load_repcount(args.repcount)
        ]
        per_station = {}
        for station in ("push_up", "sit_up"):
            mine = [c for c in clips if c[1] == station]
            if mine:
                per_station[station] = evaluate_counts(mine, make_pose, scorer_for(station))
        if per_station:  # the gate wants one number: the worst Station
            vals = list(per_station.values())
            out |= {
                "count_mae": max(v["count_mae"] for v in vals),
                "obo": min(v["obo"] for v in vals),
                "rescore_s_per_60s": max(v["rescore_s_per_60s"] for v in vals),
                "per_station": per_station,
            }
    if args.yolo_data:
        out["pck"] = evaluate_pose_pck(make_pose(), load_yolo_pose_samples(args.yolo_data))
    if args.coco_data:
        from ultralytics import YOLO

        out["coco_map"] = float(YOLO(args.model).val(data=args.coco_data).pose.map) * 100
    Path(args.out).write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
