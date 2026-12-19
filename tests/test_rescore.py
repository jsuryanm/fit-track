import json
import shutil
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime

import cv2
import numpy as np
import pytest
from services.rescore import handler as rescore
from sqlalchemy import select
from sqlalchemy.orm import Session

from ippt.common.config import default_rulebook, default_scoring
from ippt.common.keypoints import Detection
from ippt.data.synth import RepSpec, synth_attempt
from ippt.db.models import Attempt, Clip, User
from ippt.scoring.points import station_points
from ippt.scoring.scorer import Scorer
from ippt.scoring.segmenter import ThresholdPhaseModel


class FakeS3:
    def __init__(self, n_frames):
        self.n, self.downloads = n_frames, []

    def download_file(self, bucket, key, dest):
        self.downloads.append((bucket, key))
        avi = dest + ".avi"  # OpenCV can write MJPG/avi everywhere; the reader sniffs content, not the name
        out = cv2.VideoWriter(avi, cv2.VideoWriter_fourcc(*"MJPG"), 30, (64, 64))
        for _ in range(self.n):
            out.write(np.zeros((64, 64, 3), np.uint8))
        out.release()
        shutil.move(avi, dest)


class ReplayPose:
    def __init__(self, frames):
        self.frames, self.i = frames, 0

    def __call__(self, image):
        f = self.frames[min(self.i * 2, len(self.frames) - 1)]  # sampled at 15 fps from a 30 fps video
        self.i += 1
        h, w = image.shape[:2]
        s = np.array([w, h])
        return [
            Detection(
                d.box * [w, h, w, h], np.column_stack([d.keypoints[:, :2] * s, d.keypoints[:, 2]]), d.score
            )
            for d in f.detections
        ]


LIVE_AT = datetime(2024, 6, 1, tzinfo=UTC)  # the user is born in 2004: 20 then, not 22 now


@pytest.fixture
def world(monkeypatch, pg_engine):
    engine = pg_engine
    frames = synth_attempt("push_up", [RepSpec(None)] * 4)
    with Session(engine) as s:
        user = User(cognito_sub="u", birth_year=2004, consent_rescore=True)
        s.add(user)
        s.flush()
        live = Attempt(
            user_id=user.id, station="push_up", valid_reps=5, no_counts=0, unclear_reps=0, started_at=LIVE_AT
        )
        s.add(live)
        s.flush()
        s.add(Clip(attempt_id=live.id, s3_key=f"clips/{user.id}/{live.id}.webm", status="uploaded"))
        s.commit()
        ids = (user.id, live.id)

    @contextmanager
    def scope():
        with Session(engine) as session:
            yield session
            session.commit()

    s3 = FakeS3(len(frames))
    monkeypatch.setattr(rescore, "session_scope", scope)
    monkeypatch.setattr(
        rescore,
        "build_runtime",
        lambda: (
            s3,
            lambda: ReplayPose(frames),
            lambda station: Scorer(
                station,
                ThresholdPhaseModel(station, default_scoring()),
                default_rulebook(),
                default_scoring(),
            ),
            {"pose": "test"},
        ),
    )
    return engine, ids, s3


def event(user_id, attempt_id, key=None):
    key = key or f"clips/{user_id}/{attempt_id}.webm"
    return {
        "Records": [{"s3": {"bucket": {"name": "clips-bucket"}, "object": {"key": key.replace("/", "%2F")}}}]
    }


def test_handler_saves_rescored_attempt_updates_clip_and_logs_emf(world, capsys):
    engine, (user_id, attempt_id), s3 = world
    rescore.handler(event(user_id, attempt_id), None)
    assert s3.downloads == [("clips-bucket", f"clips/{user_id}/{attempt_id}.webm")]
    with Session(engine) as s:
        rescored = s.scalars(select(Attempt).where(Attempt.source == "rescore")).one()
        assert rescored.valid_reps == 4 and rescored.user_id == user_id
        assert rescored.model_versions == {"pose": "test"}
        assert rescored.started_at == LIVE_AT  # dated like the live Attempt, not "now"
        assert rescored.station_points == station_points("push_up", 20, 4).points
        assert s.scalars(select(Clip)).one().status == "rescored"
    emf = [json.loads(line) for line in capsys.readouterr().out.splitlines() if line.startswith("{")]
    assert len(emf) == 1
    assert emf[0]["live_vs_server_gap"] == 1  # live said 5, server counted 4
    assert 0.0 < emf[0]["mean_keypoint_conf"] <= 1.0
    names = [m["Name"] for m in emf[0]["_aws"]["CloudWatchMetrics"][0]["Metrics"]]
    assert names == ["live_vs_server_gap", "mean_keypoint_conf"]


def test_unknown_key_and_missing_clip_are_skipped_not_fatal(world):
    engine, (user_id, _), s3 = world
    rescore.handler(event(user_id, uuid.uuid4(), key="models/other.bin"), None)
    rescore.handler(event(user_id, uuid.uuid4()), None)  # a clip nobody asked for
    assert s3.downloads == []
    with Session(engine) as s:
        assert s.scalars(select(Attempt).where(Attempt.source == "rescore")).first() is None


def test_parse_key():
    u, a = uuid.uuid4(), uuid.uuid4()
    assert rescore.parse_key(f"clips/{u}/{a}.webm") == (u, a)
    assert rescore.parse_key(f"clips/{u}/{a}.mp4") == (u, a)
    assert rescore.parse_key("clips/not-a-uuid/x.webm") is None
