"""RepCount: per-video Rep spans (annotation.csv) and per-frame phase labels for the segmenter."""

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ippt.common.config import ScoringConfig, Station
from ippt.scoring.segmenter import _F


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
