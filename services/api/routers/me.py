from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ippt.db.models import Attempt, Clip, User
from ippt.log import get_logger
from ippt.schemas import UserOut, UserUpdate
from ippt.settings import get_settings
from services.api.deps import current_user, get_s3, get_session

router = APIRouter(tags=["me"])
log = get_logger(__name__)


@router.get("/me", response_model=UserOut)
def read_me(user: User = Depends(current_user), session: Session = Depends(get_session)):
    return session.get(User, user.id)


@router.put("/me", response_model=UserOut)
def update_me(data: UserUpdate, user: User = Depends(current_user), session: Session = Depends(get_session)):
    row = session.get(User, user.id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(row, field, value)
    session.flush()
    return row


@router.delete("/me", status_code=204)
def delete_me(
    user: User = Depends(current_user), session: Session = Depends(get_session), s3=Depends(get_s3)
):
    keys = session.scalars(select(Clip.s3_key).join(Attempt).where(Attempt.user_id == user.id)).all()
    session.delete(session.get(User, user.id))  # cascades to Attempts, Reps and Clips
    session.flush()
    for key in (
        keys
    ):  # the database is the source of truth; a failed S3 delete is logged, the 30-day rule catches it
        try:
            s3.delete_object(Bucket=get_settings().clips_bucket, Key=key)
        except Exception:
            log.exception("could not delete clip {}", key)
