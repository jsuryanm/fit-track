import copy

import numpy as np
import pytest

from ippt.common.config import default_setup_check
from ippt.common.keypoints import KP
from ippt.data.synth import synth_attempt
from ippt.scoring.setup_check import MESSAGES, SetupChecker


def _run(frames, station="push_up"):
    checker = SetupChecker(station, default_setup_check())
    status = None
    for f in frames:
        status = checker.update(f)
    return status


@pytest.mark.parametrize("station", ["push_up", "sit_up"])
def test_good_start_pose_passes_after_hold(station):
    frames = synth_attempt(station, [], lead_s=2.1, tail_s=0.0)
    status = _run(frames, station)
    assert status.passed and status.message is None


def test_not_passed_before_hold():
    frames = synth_attempt("push_up", [], lead_s=1.0, tail_s=0.0)
    status = _run(frames)
    assert not status.passed and status.message is None


def test_cropped_feet_gives_whole_body_message():
    frames = synth_attempt("push_up", [], lead_s=2.1, tail_s=0.0)
    for f in frames:
        f.detections[0].keypoints[[KP.L_ANKLE, KP.R_ANKLE], 2] = 0.0
    status = _run(frames)
    assert not status.passed and status.message == MESSAGES["whole_body"]


def test_two_large_people_gives_one_person_message():
    frames = synth_attempt("push_up", [], lead_s=2.1, tail_s=0.0)
    for f in frames:
        f.detections.append(copy.deepcopy(f.detections[0]))
    status = _run(frames)
    assert not status.passed and status.message == MESSAGES["one_person"]


def test_no_one_in_frame_gives_one_person_message():
    frames = synth_attempt("push_up", [], lead_s=0.5, tail_s=0.0)
    for f in frames:
        f.detections.clear()
    assert _run(frames).message == MESSAGES["one_person"]


def test_front_on_camera_gives_angle_message():
    frames = synth_attempt("push_up", [], lead_s=2.1, tail_s=0.0)
    for f in frames:
        k = f.detections[0].keypoints
        mid = k[[KP.L_SHOULDER, KP.R_SHOULDER], 0].mean()
        k[KP.L_SHOULDER, 0], k[KP.R_SHOULDER, 0] = mid - 0.1, mid + 0.1
    status = _run(frames)
    assert not status.passed and status.message == MESSAGES["angle"]


def test_upright_body_gives_low_camera_message():
    frames = synth_attempt("push_up", [], lead_s=2.1, tail_s=0.0)
    for f in frames:
        k = f.detections[0].keypoints
        k[:, 0], k[:, 1] = k[:, 1].copy(), k[:, 0].copy()  # rotate 90°: body vertical
        f.detections[0].box = np.array([k[:, 0].min(), k[:, 1].min(), k[:, 0].max(), k[:, 1].max()])
    status = _run(frames)
    assert not status.passed and status.message == MESSAGES["low_camera"]


def test_shaky_camera_gives_steady_message():
    frames = synth_attempt("push_up", [], lead_s=2.1, tail_s=0.0)
    for i, f in enumerate(frames):
        d = f.detections[0]
        shift = 0.05 * (i % 2)
        d.keypoints[:, 0] += shift
        d.box = d.box + np.array([shift, 0, shift, 0])
    status = _run(frames)
    assert not status.passed and status.message == MESSAGES["steady"]


def test_recovers_after_a_failure():
    bad = synth_attempt("push_up", [], lead_s=1.0, tail_s=0.0)
    for f in bad:
        f.detections[0].keypoints[[KP.L_ANKLE, KP.R_ANKLE], 2] = 0.0
    good = synth_attempt("push_up", [], lead_s=2.2, tail_s=0.0)
    for f in good:
        f.t_ms += 1100
    assert _run(bad + good).passed
