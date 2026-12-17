"""Metrics in plain code (SPEC §9.1)."""

from collections.abc import Sequence

import numpy as np


def pck(pred: np.ndarray, gt: np.ndarray, torso: np.ndarray, thr: float = 0.1) -> float:
    """PCK@thr in percent: share of visible joints within `thr` × torso length of the true joint.

    pred [N, 17, ≥2], gt [N, 17, 3] (x, y, visible), torso [N] in the same units as the coordinates.
    """
    dist = np.linalg.norm(pred[..., :2] - gt[..., :2], axis=-1)
    hit = dist <= thr * np.asarray(torso)[:, None]
    visible = gt[..., 2] > 0
    return float(100 * hit[visible].sum() / visible.sum())


def count_mae(pred: np.ndarray, gt: np.ndarray) -> float:
    """Average number of reps the count is off by."""
    return float(np.abs(np.asarray(pred) - np.asarray(gt)).mean())


def obo(pred: np.ndarray, gt: np.ndarray) -> float:
    """Off-by-one accuracy: share of clips counted within ±1 rep."""
    return float((np.abs(np.asarray(pred) - np.asarray(gt)) <= 1).mean())


def per_reason_prf(
    pred: Sequence[Sequence[str]], gt: Sequence[Sequence[str]], codes: Sequence[str]
) -> dict[str, dict[str, float]]:
    """Precision, recall and F1 for each No-count Reason code over a list of Reps."""
    out = {}
    for code in codes:
        p = np.array([code in r for r in pred])
        g = np.array([code in r for r in gt])
        tp, fp, fn = int((p & g).sum()), int((p & ~g).sum()), int((~p & g).sum())
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        out[code] = {"precision": precision, "recall": recall, "f1": f1}
    return out


def bland_altman(a: np.ndarray, b: np.ndarray) -> tuple[float, float, float]:
    """(bias, lower limit, upper limit) of a − b; limits are bias ± 1.96 standard deviations."""
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    bias, sd = float(d.mean()), float(d.std(ddof=1)) if len(d) > 1 else 0.0
    return bias, bias - 1.96 * sd, bias + 1.96 * sd
