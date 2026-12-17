import base64
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from ippt.db.models import Attempt, User
from ippt.db.service import save_attempt
from ippt.schemas import AttemptCreate, AttemptDetail, AttemptOut, AttemptSummary, Page, Station
from services.api.deps import current_user, get_session

router = APIRouter(tags=["attempts"])


def _encode(a: Attempt) -> str:
    return base64.urlsafe_b64encode(f"{a.started_at.isoformat()}|{a.id}".encode()).decode()


def _decode(cursor: str) -> tuple[datetime, uuid.UUID]:
    try:
        ts, _, ident = base64.urlsafe_b64decode(cursor.encode()).decode().partition("|")
        return datetime.fromisoformat(ts), uuid.UUID(ident)
    except ValueError as e:
        raise HTTPException(422, "invalid cursor") from e


@router.post("/attempts", status_code=201, response_model=AttemptOut)
def create_attempt(
    data: AttemptCreate, user: User = Depends(current_user), session: Session = Depends(get_session)
):
    return save_attempt(session, session.get(User, user.id), data)


@router.get("/attempts", response_model=Page[AttemptSummary])
def list_attempts(
    station: Station | None = None,
    limit: int = Query(20, ge=1, le=100),
    cursor: str | None = None,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
):
    query = select(Attempt).where(Attempt.user_id == user.id)
    if station:
        query = query.where(Attempt.station == station)
    if cursor:
        ts, ident = _decode(cursor)
        query = query.where(or_(Attempt.started_at < ts, and_(Attempt.started_at == ts, Attempt.id < ident)))
    rows = session.scalars(
        query.order_by(Attempt.started_at.desc(), Attempt.id.desc()).limit(limit + 1)
    ).all()
    page = rows[:limit]
    return Page(items=page, next_cursor=_encode(page[-1]) if len(rows) > limit else None)


@router.get("/attempts/{attempt_id}", response_model=AttemptDetail)
def read_attempt(
    attempt_id: uuid.UUID, user: User = Depends(current_user), session: Session = Depends(get_session)
):
    attempt = session.get(Attempt, attempt_id)
    if attempt is None or attempt.user_id != user.id:  # someone else's Attempt looks like a missing one
        raise HTTPException(404, "attempt not found")
    return attempt
