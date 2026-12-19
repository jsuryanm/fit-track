"""Deterministic synthetic Attempts: side-view stick-figure push-ups and sit-ups as Frames.

Used by tests, by the Python→TypeScript parity fixtures, and to smoke-test training code
without a dataset. Each RepSpec can carry one deliberate fault (a No-count Reason code), so
the expected verdict of every Rep is known.

Coordinates are normalised image coords (x right, y down), the Subject faces right
(head at larger x) unless facing="left".
"""

from dataclasses import dataclass

import numpy as np

from ippt.common.config import Station
from ippt.common.keypoints import KP, Detection, Frame

# Segment lengths, in normalised image units.
TORSO, UPPER_ARM, FOREARM, THIGH, SHIN = 0.25, 0.13, 0.13, 0.21, 0.20
FLOOR_Y = 0.80
NEAR_CONF, FAR_CONF, LOW_CONF = 0.9, 0.4, 0.2


@dataclass(frozen=True)
class RepSpec:
    fault: str | None = None  # a No-count Reason code such as "P1", or None for a clean Rep
    duration_s: float = 1.6
    depth: float = 1.0  # < 1 makes a half-Rep that stops short of the bottom


def _circle_intersections(c1, r1, c2, r2):
    """Both intersection points of two circles (or the closest point twice if they don't meet)."""
    d = float(np.linalg.norm(c2 - c1))
    r1 = min(r1, d + r2)
    a = (r1**2 - r2**2 + d**2) / (2 * d)
    h = np.sqrt(max(r1**2 - a**2, 0.0))
    mid = c1 + a * (c2 - c1) / d
    perp = np.array([-(c2 - c1)[1], (c2 - c1)[0]]) / d
    return mid + h * perp, mid - h * perp


def _unit(deg: float) -> np.ndarray:
    """Unit vector at `deg` degrees above the +x axis (y is down, so 'up' is -y)."""
    r = np.radians(deg)
    return np.array([np.cos(r), -np.sin(r)])


def _pushup_pose(elbow_deg: float, fault: str | None) -> dict[str, np.ndarray]:
    wrist = np.array([0.70, FLOOR_Y])
    ankle = np.array([0.15, FLOOR_Y - 0.02])
    arm = np.sqrt(UPPER_ARM**2 + FOREARM**2 - 2 * UPPER_ARM * FOREARM * np.cos(np.radians(elbow_deg)))
    if fault == "P4":  # knees on the floor: body pivots at the knee
        knee = np.array([ankle[0] + SHIN * 0.95, FLOOR_Y - 0.02])
        ankle = knee + np.array([-SHIN * 0.75, -SHIN * 0.6])
        body = TORSO + THIGH
        pivot = knee
    else:
        body = TORSO + THIGH + SHIN
        pivot = ankle
    s1, s2 = _circle_intersections(wrist, arm, pivot, body)
    shoulder = s1 if s1[1] < s2[1] else s2  # the one above the floor
    e1, e2 = _circle_intersections(wrist, FOREARM, shoulder, UPPER_ARM)
    elbow = e1 if e1[0] < e2[0] else e2  # elbows point back, towards the feet
    direction = (pivot - shoulder) / np.linalg.norm(pivot - shoulder)
    hip = shoulder + direction * TORSO
    if fault == "P3":  # hips sag towards the floor; legs stay straight from hip to ankle
        hip = hip + np.array([0.0, 0.10])
    if fault != "P4":
        knee = hip + (ankle - hip) * THIGH / (THIGH + SHIN)
    return {"SHOULDER": shoulder, "ELBOW": elbow, "WRIST": wrist, "HIP": hip, "KNEE": knee,
            "ANKLE": ankle, "NOSE": shoulder + np.array([0.07, -0.01])}


def _situp_pose(torso_deg: float, fault: str | None) -> dict[str, np.ndarray]:
    """Lying on the back, head to the left, knees bent, feet to the right."""
    hip = np.array([0.45, FLOOR_Y - 0.03])
    knee_deg = 150.0 if fault == "S4" else 90.0  # hip-knee-ankle angle
    thigh_dir = _unit(45.0)
    knee = hip + thigh_dir * THIGH
    shin_dir = _unit(45.0 - (180.0 - knee_deg))
    ankle = knee + shin_dir * SHIN
    torso_dir = _unit(180.0 - torso_deg)  # points from hip to shoulder, to the left and up
    shoulder = hip + torso_dir * TORSO
    chest = shoulder + (hip - shoulder) / 3.0
    front = np.array([torso_dir[1], -torso_dir[0]])  # normal pointing towards the knees
    if front[0] < 0:
        front = -front
    elbow = chest + front * 0.17 - torso_dir * 0.04  # elbows forward, reach the knee when sitting up
    # Arms crossed: wrist on the chest. Fault S2: hands behind the head instead.
    wrist = shoulder + torso_dir * 0.12 if fault == "S2" else chest + front * 0.02
    return {"SHOULDER": shoulder, "ELBOW": elbow, "WRIST": wrist, "HIP": hip, "KNEE": knee,
            "ANKLE": ankle, "NOSE": shoulder + torso_dir * 0.07}


# (start angle, end angle) of the driving joint for each station, and how faults change them.
_PUSHUP = {"top": 178.0, "bottom": 70.0}
_SITUP = {"top": 4.0, "bottom": 82.0}


def _drive_range(station: Station, fault: str | None, depth: float) -> tuple[float, float]:
    rng = dict(_PUSHUP if station == "push_up" else _SITUP)
    if fault == "P1":
        rng["top"] = 145.0
    if fault == "P2":
        rng["bottom"] = 112.0
    if fault == "S1":
        rng["bottom"] = 55.0
    if fault == "S3":
        rng["top"] = 40.0
    bottom = rng["top"] + depth * (rng["bottom"] - rng["top"])
    return rng["top"], bottom


def _keypoints(pose: dict[str, np.ndarray], rng: np.random.Generator, low_conf: bool) -> np.ndarray:
    kp = np.zeros((17, 3))
    noise = 0.005 * TORSO
    for joint in ("SHOULDER", "ELBOW", "WRIST", "HIP", "KNEE", "ANKLE"):
        x, y = pose[joint] + rng.normal(0.0, noise, 2)
        conf = LOW_CONF if low_conf and joint in ("ELBOW", "WRIST") else NEAR_CONF
        kp[getattr(KP, "R_" + joint)] = (x, y, conf)
        kp[getattr(KP, "L_" + joint)] = (x - 0.01, y - 0.01, FAR_CONF)
    kp[KP.NOSE] = (*pose["NOSE"], NEAR_CONF)
    for i in (KP.R_EYE, KP.R_EAR):
        kp[i] = (*pose["NOSE"], 0.6)
    return kp


def _box(kp: np.ndarray) -> np.ndarray:
    seen = kp[kp[:, 2] > 0, :2]
    return np.array([*(seen.min(axis=0) - 0.02), *(seen.max(axis=0) + 0.02)])


def _mirror(kp: np.ndarray) -> np.ndarray:
    out = kp.copy()
    out[:, 0] = 1.0 - out[:, 0]
    for left, right in KP.LR_PAIRS:
        out[[left, right]] = out[[right, left]]
    return out


def _walker(t_s: float, start_s: float) -> Detection | None:
    """A standing person crossing in front of the camera over 2 s."""
    u = (t_s - start_s) / 2.0
    if not 0.0 <= u <= 1.0:
        return None
    x = 0.05 + 0.9 * u
    kp = np.zeros((17, 3))
    ys = {"SHOULDER": 0.25, "ELBOW": 0.38, "WRIST": 0.5, "HIP": 0.5, "KNEE": 0.68, "ANKLE": 0.86}
    for joint, y in ys.items():
        kp[getattr(KP, "R_" + joint)] = (x, y, 0.9)
        kp[getattr(KP, "L_" + joint)] = (x + 0.03, y, 0.9)
    kp[KP.NOSE] = (x, 0.15, 0.9)
    return Detection(box=_box(kp), keypoints=kp, score=0.9)


def synth_attempt(
    station: Station,
    reps: list[RepSpec],
    fps: int = 30,
    facing: str = "right",
    seed: int = 0,
    extra_person: bool = False,
    low_conf_reps: frozenset[int] | set[int] = frozenset(),
    lead_s: float = 0.5,
    gap_s: float = 0.3,
    tail_s: float = 0.5,
) -> list[Frame]:
    """Frames for an Attempt: hold the start position, do each Rep, hold again."""
    rng = np.random.default_rng(seed)
    pose_fn = _pushup_pose if station == "push_up" else _situp_pose

    # Build a timeline of (drive angle, fault, rep index or None) per frame.
    timeline: list[tuple[float, str | None, int | None]] = []
    start_angle = _drive_range(station, None, 1.0)[0]
    timeline += [(start_angle, None, None)] * round(lead_s * fps)
    for i, spec in enumerate(reps):
        top, bottom = _drive_range(station, spec.fault, spec.depth)
        n = round(spec.duration_s * fps)
        for k in range(n):
            phase = (1 - np.cos(2 * np.pi * k / n)) / 2  # 0 → 1 → 0
            timeline.append((top + (bottom - top) * phase, spec.fault, i))
        rest = round(gap_s * fps) if i < len(reps) - 1 else 0
        timeline += [(top, spec.fault, i)] * rest
    end_angle = start_angle if not reps else _drive_range(station, reps[-1].fault, 1.0)[0]
    timeline += [(end_angle, None, None)] * round(tail_s * fps)

    walker_start = (len(timeline) / fps) * 0.4
    frames = []
    for idx, (drive, fault, rep_i) in enumerate(timeline):
        kp = _keypoints(pose_fn(drive, fault), rng, rep_i in low_conf_reps)
        if facing == "left":
            kp = _mirror(kp)
        t_ms = round(idx * 1000 / fps)
        dets = [Detection(box=_box(kp), keypoints=kp, score=0.9)]
        if extra_person and (w := _walker(t_ms / 1000, walker_start)) is not None:
            dets.append(w)
        frames.append(Frame(t_ms=t_ms, detections=dets))
    return frames
