"""RepCount: per-video Rep spans (annotation.csv) and per-frame phase labels for the segmenter."""

import csv
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from ippt.common.config import ScoringConfig, Station
from ippt.common.exceptions import DataError
from ippt.common.log import get_logger
from ippt.inference.pose import PoseEstimator
from ippt.scoring.features import frame_features
from ippt.scoring.segmenter import _F, PHASES

log = get_logger(__name__)

RC_CLASS = {"push_up": "push_up", "sit_up": "situp"}  # RepCount's names for our Stations


@dataclass
class RepCountClip:
    video: str
    cls: str
    reps: list[tuple[int, int]]  # (start_frame, end_frame) of each Rep


def load_repcount(path: str | Path, classes: tuple[str, ...] = ("push_up", "situp")) -> list[RepCountClip]:
    """Read annotation.csv: columns name, class, count, L1, L2, ...; L pairs are Rep start/end frames."""
    clips = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if row["class"] not in classes:
                continue
            marks = [
                int(row[k])
                for k in sorted((k for k in row if k.startswith("L")), key=lambda k: int(k[1:]))
                if row[k] not in ("", None)
            ]
            clips.append(
                RepCountClip(row["name"], row["class"], list(zip(marks[::2], marks[1::2], strict=False)))
            )
    return clips


def phase_labels(
    feats: np.ndarray, reps: list[tuple[int, int]], station: Station, cfg: ScoringConfig
) -> list[str]:
    """Per-frame phase (top / going_down / bottom / going_up) from Rep spans and the driving joint."""
    ref = cfg.drive[station]
    col, top_ref, bottom_ref = ref.feature, ref.top, ref.bottom
    depth = np.clip((feats[:, _F[col]] - top_ref) / (bottom_ref - top_ref), 0.0, 1.0)
    labels = ["top"] * len(feats)
    for start, end in reps:
        end = min(end, len(feats) - 1)
        deepest = start + int(np.argmax(depth[start : end + 1]))
        for i in range(start, end + 1):
            if depth[i] < cfg.top_below:
                continue
            labels[i] = (
                "bottom" if depth[i] > cfg.bottom_above else ("going_down" if i <= deepest else "going_up")
            )
    return labels


def build_segmenter_data(
    annotation: str | Path,
    videos: str | Path,
    station: Station,
    pose: PoseEstimator,
    cfg: ScoringConfig,
    out: str | Path,
    sample_fps: float = 15,
) -> int:
    """Run pose on every RepCount clip of a Station and save the Rep Segmenter's training arrays.

    Writes `out` (.npz) with `feats` [N, F], `labels` [N] (indices into PHASES) and `offsets` [M+1], the
    layout `train.tcn.load_sequences` reads. Frames are sampled at `sample_fps`, the rate the re-score
    Lambda uses; Rep spans are rescaled to match. Returns the number of clips written.
    """
    feats_all: list[np.ndarray] = []
    labels_all: list[np.ndarray] = []
    for clip in load_repcount(annotation, (RC_CLASS[station],)):
        cap = cv2.VideoCapture(str(Path(videos) / clip.video))
        if not cap.isOpened():
            log.warning("skipping {}: cannot open video", clip.video)
            continue
        step = max(1, round((cap.get(cv2.CAP_PROP_FPS) or 30.0) / sample_fps))
        rows: list[np.ndarray] = []
        idx = 0
        while True:
            ok, image = cap.read()
            if not ok:
                break
            if idx % step == 0:
                people = pose(image)
                if people:  # the Subject is the largest person; frames with nobody repeat the last row
                    rows.append(frame_features(max(people, key=lambda d: d.area).keypoints))
                elif rows:
                    rows.append(rows[-1])
            idx += 1
        cap.release()
        if not rows or not clip.reps:
            log.warning("skipping {}: no usable frames or Reps", clip.video)
            continue
        feats = np.array(rows, np.float32)
        reps = [(a // step, b // step) for a, b in clip.reps if a // step < len(feats)]
        names = phase_labels(feats, reps, station, cfg)
        feats_all.append(feats)
        labels_all.append(np.array([PHASES.index(n) for n in names]))
    if not feats_all:
        raise DataError(f"no usable {station} clips under {videos}")
    offsets = np.cumsum([0] + [len(f) for f in feats_all])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    np.savez(out, feats=np.concatenate(feats_all), labels=np.concatenate(labels_all), offsets=offsets)
    return len(feats_all)
