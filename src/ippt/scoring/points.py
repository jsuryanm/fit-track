"""Stage ⑦: convert Valid Reps to Station Points using the IPPT table for the Subject's age."""

import json
from dataclasses import dataclass
from functools import cache
from importlib import resources

from ippt.common.config import Station


@dataclass
class PointsResult:
    points: int
    reps_to_next: int | None  # more Valid Reps for the next point; None at the maximum


@cache
def load_table(station: Station) -> dict:
    return json.loads(resources.files("ippt.points_tables").joinpath(f"{station}.json").read_text())


def age_group(age: int) -> int:
    """Index of the age group (0 = up to 21 ... last = 60 and above) in the tables."""
    if age < 18:
        raise ValueError(f"IPPT starts at age 18, got {age}")
    groups = load_table("push_up")["groups"]
    for i, g in enumerate(groups):
        if age <= g["max_age"]:
            return i
    return len(groups) - 1


def station_points(station: Station, age: int, valid_reps: int) -> PointsResult:
    by_reps = {int(r): p for r, p in load_table(station)["groups"][age_group(age)]["points_by_reps"].items()}
    points = by_reps.get(min(valid_reps, max(by_reps)), 0) if valid_reps > 0 else 0
    nxt = next((r for r in sorted(by_reps) if r > valid_reps and by_reps[r] > points), None)
    return PointsResult(points, None if nxt is None else nxt - valid_reps)
