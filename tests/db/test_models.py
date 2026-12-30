from datetime import UTC, datetime
from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import inspect, select, text
from sqlalchemy.orm import Session

from ippt.common.config import default_rulebook, default_scoring
from ippt.data.synth import RepSpec, synth_attempt
from ippt.db.models import Attempt, Base, Clip, Rep, User
from ippt.db.schemas import AttemptCreate, RepIn
from ippt.db.service import save_attempt
from ippt.scoring.points import station_points
from ippt.scoring.scorer import Scorer
from ippt.scoring.segmenter import ThresholdPhaseModel


@pytest.fixture
def session(pg_engine):
    with Session(pg_engine) as s:
        yield s


def make_user(session, **kw):
    user = User(cognito_sub=kw.pop("sub", "sub-1"), **kw)
    session.add(user)
    session.flush()
    return user


def rep(no, result="valid", reasons=None):
    return RepIn(rep_no=no, result=result, reasons=reasons or [], start_ms=no * 2000, end_ms=no * 2000 + 1500)


def test_create_user_attempt_reps_and_read_back(session):
    user = make_user(session, birth_year=2004)
    data = AttemptCreate(
        station="push_up", reps=[rep(0), rep(1, "no_count", ["P1", "P3"]), rep(2, "unclear")]
    )
    attempt = save_attempt(session, user, data)
    session.commit()
    got = session.scalars(select(Attempt)).one()
    assert (got.valid_reps, got.no_counts, got.unclear_reps) == (1, 1, 1)  # counted from Reps, not trusted
    assert got.source == "live" and got.user_id == user.id and got.id == attempt.id
    assert [r.reasons for r in sorted(got.reps, key=lambda r: r.rep_no)] == [[], ["P1", "P3"], []]


def test_station_points_computed_from_birth_year(session):
    user = make_user(session, birth_year=2004)  # 22 in 2026
    started = datetime(2026, 6, 1, tzinfo=UTC)
    reps = [rep(i) for i in range(20)]
    a = save_attempt(session, user, AttemptCreate(station="push_up", reps=reps, started_at=started))
    assert a.station_points == station_points("push_up", 22, 20).points
    no_age = make_user(session, sub="sub-2")
    assert save_attempt(session, no_age, AttemptCreate(station="push_up", reps=reps)).station_points is None


def test_save_attempt_from_scorer_result_keeps_shadow_and_source(session):
    scorer = Scorer(
        "push_up", ThresholdPhaseModel("push_up", default_scoring()), default_rulebook(), default_scoring()
    )
    for f in synth_attempt("push_up", [RepSpec(None)] * 3):
        scorer.process(f)
    result = scorer.finish(22)
    user = make_user(session)
    a = save_attempt(session, user, result, source="rescore", model_versions={"pose": "v1"})
    session.commit()
    assert a.source == "rescore" and a.valid_reps == 3 and a.model_versions == {"pose": "v1"}
    assert a.station_points == result.station_points
    assert [r.rep_no for r in a.reps] == [0, 1, 2] and all(r.judge == "rules" for r in a.reps)


def test_deleting_user_cascades_to_attempts_reps_and_clips(session):
    user = make_user(session)
    a = save_attempt(session, user, AttemptCreate(station="sit_up", reps=[rep(0), rep(1)]))
    session.add(Clip(attempt_id=a.id, s3_key="clips/x/y.webm", status="uploaded"))
    session.commit()
    session.delete(user)
    session.commit()
    for model in (Attempt, Rep, Clip):
        assert session.scalars(select(model)).all() == []


def test_database_level_cascade_on_bulk_delete(session):
    user = make_user(session)
    save_attempt(session, user, AttemptCreate(station="push_up", reps=[rep(0)]))
    session.commit()
    session.execute(User.__table__.delete())  # bypasses ORM cascades: the FK must do it
    session.commit()
    assert session.scalars(select(Rep)).all() == []


def test_cognito_sub_is_unique(session):
    make_user(session, sub="same")
    with pytest.raises(Exception, match="UNIQUE|unique"):
        make_user(session, sub="same")


def test_alembic_upgrade_head_matches_models(pg_url, pg_engine):
    Base.metadata.drop_all(pg_engine)  # migrations must build the schema from nothing
    cfg = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", pg_url)
    try:
        command.upgrade(cfg, "head")
        assert {"users", "attempts", "reps", "clips"} <= set(inspect(pg_engine).get_table_names())
        with pg_engine.connect() as conn:
            diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)
        assert diff == [], f"migration drifted from models: {diff}"
    finally:  # leave the shared schema as the other tests expect it
        Base.metadata.drop_all(pg_engine)
        with pg_engine.begin() as conn:
            conn.execute(text("DROP TABLE IF EXISTS alembic_version"))
        Base.metadata.create_all(pg_engine)
