from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ippt.common.log import get_logger
from ippt.common.settings import get_settings
from ippt.db.models import Attempt, Clip, User
from ippt.db.schemas import UserOut, UserUpdate
from services.api.deps import current_user, get_s3, get_session

router = APIRouter(tags=["me"])
log = get_logger(__name__)


@router.get("/me", response_model=UserOut)
def read_me(user: User = Depends(current_user)):
    return user


@router.put("/me", response_model=UserOut)
def update_me(data: UserUpdate, user: User = Depends(current_user), session: Session = Depends(get_session)):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    session.flush()
    return user


@router.delete("/me", status_code=204)
def delete_me(
    user: User = Depends(current_user), session: Session = Depends(get_session), s3=Depends(get_s3)
):
    keys = session.scalars(select(Clip.s3_key).join(Attempt).where(Attempt.user_id == user.id)).all()
    session.delete(user)  # cascades to Attempts, Reps and Clips
    session.flush()
    # The database is the source of truth: a failed S3 delete is logged and the 30-day lifecycle catches it.
    for key in keys:
        try:
            s3.delete_object(Bucket=get_settings().clips_bucket, Key=key)
        except Exception:
            log.exception("could not delete clip {}", key)
