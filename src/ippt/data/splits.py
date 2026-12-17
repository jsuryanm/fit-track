import random
from collections.abc import Callable, Sequence
from typing import TypeVar

T = TypeVar("T")


def split_by_group(
    items: Sequence[T],
    key: Callable[[T], str],
    ratios: tuple[float, float, float] = (0.7, 0.15, 0.15),
    seed: int = 0,
) -> dict[str, list[T]]:
    """Split into train/val/test so that every group (a video, a subject) lands in exactly one split.

    Frames of one video are near-duplicates; splitting them across train and test would leak.
    """
    groups = sorted({key(i) for i in items})
    random.Random(seed).shuffle(groups)
    n = len(groups)
    n_val, n_test = round(n * ratios[1]), round(n * ratios[2])
    n_train = max(1, n - n_val - n_test)
    where = {g: "train" for g in groups[:n_train]}
    where |= {g: "val" for g in groups[n_train : n_train + n_val]}
    where |= {g: "test" for g in groups[n_train + n_val :]}
    out: dict[str, list[T]] = {"train": [], "val": [], "test": []}
    for item in items:
        out[where[key(item)]].append(item)
    return out
