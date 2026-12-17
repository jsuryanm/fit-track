import numpy as np

from ippt.keypoints import Frame
from ippt.synth import RepSpec, synth_attempt
from ippt.tracking import SubjectLock


def _attempt(**kw):
    return synth_attempt("push_up", [RepSpec(None)] * 4, **kw)


def test_ignores_walker():
    clean = _attempt()
    busy = _attempt(extra_person=True)
    assert any(len(f.detections) == 2 for f in busy)
    lock = SubjectLock()
    assert lock.lock(busy[0])
    for c, b in zip(clean, busy, strict=True):
        got = lock.update(b)
        assert got is not None
        np.testing.assert_allclose(got.keypoints, c.detections[0].keypoints)


def test_uses_track_ids():
    frames = _attempt(extra_person=True)
    for f in frames:
        for d, tid in zip(f.detections, (7, 9), strict=False):
            d.track_id = tid
    lock = SubjectLock()
    assert lock.lock(frames[0])
    for f in frames:
        got = lock.update(f)
        assert got is not None and got.track_id == 7
    # Even when the Subject's box jumps far away (IoU would fail), the id keeps the lock.
    f = frames[-1]
    f.detections[0].box = f.detections[0].box + np.array([0.6, 0.0, 0.6, 0.0])
    got = lock.update(f)
    assert got is not None and got.track_id == 7


def test_lost_then_recovered():
    frames = _attempt()
    lock = SubjectLock(lost_s=1.0)
    assert lock.lock(frames[0])
    seen = []
    for f in frames:
        gone = 2000 <= f.t_ms < 3500
        seen.append(lock.update(Frame(f.t_ms, [] if gone else f.detections)))
    assert all(s is None for s, f in zip(seen, frames, strict=True) if 2000 <= f.t_ms < 3500)
    assert seen[-1] is not None
    assert abs(lock.lost_ms_total - 1500) <= 100


def test_lock_returns_false_without_people():
    assert SubjectLock().lock(Frame(0, [])) is False
