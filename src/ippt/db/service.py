"""Save an Attempt. One function for the live API and the re-score Lambda, so both store the same shape."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from ippt.db.models import Attempt, Rep, User
from ippt.db.schemas import AttemptCreate, RepIn
from ippt.scoring.points import station_points
from ippt.scoring.scorer import AttemptResult


def _reps_from_result(result: AttemptResult) -> list[RepIn]:
    return [
        RepIn(
            rep_no=r.index,
            result=r.verdict.result,
            reasons=r.verdict.reasons,
            measurements=r.verdict.measurements,
            judge=r.verdict.judge,
            shadow_result=r.shadow.to_dict() if r.shadow else None,
            start_ms=r.start_ms,
            end_ms=r.end_ms,
        )
        for r in result.reps
    ]


def save_attempt(
    session: Session,
    user: User,
    data: AttemptResult | AttemptCreate,
    *,
    source: str = "live",
    model_versions: dict | None = None,
    camera_angle: str | None = None,
    started_at: datetime | None = None,
) -> Attempt:
    """Store an Attempt and its Reps. Counts come from the Reps, and Station Points are computed here."""
    if isinstance(data, AttemptResult):
        station, reps, points = data.station, _reps_from_result(data), data.station_points
    else:
        station, reps, points = data.station, data.reps, None
        model_versions = model_versions or data.model_versions
        camera_angle = camera_angle or data.camera_angle
        started_at = started_at or data.started_at
    started_at = started_at or datetime.now(UTC)
    valid = sum(r.result == "valid" for r in reps)
    if points is None and user.birth_year is not None:
        age = started_at.year - user.birth_year
        points = station_points(station, age, valid).points if age >= 18 else None

    attempt = Attempt(
        user_id=user.id,
        station=station,
        valid_reps=valid,
        no_counts=sum(r.result == "no_count" for r in reps),
        unclear_reps=sum(r.result == "unclear" for r in reps),
        station_points=points,
        camera_angle=camera_angle,
        model_versions=model_versions or {},
        source=source,
        started_at=started_at,
        reps=[Rep(**r.model_dump()) for r in reps],
    )
    session.add(attempt)
    session.flush()
    return attempt
