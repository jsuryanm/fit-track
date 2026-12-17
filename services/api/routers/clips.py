import uuid
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ippt.db.models import Attempt, Clip, User
from ippt.schemas import ClipRequest, PresignedUpload
from ippt.settings import get_settings
from services.api.deps import current_user, get_s3, get_session

router = APIRouter(tags=["clips"])
EXPIRES_IN = 600
MAX_BYTES = 50_000_000
RETENTION = timedelta(days=30)


@router.post("/attempts/{attempt_id}/clip", response_model=PresignedUpload)
def request_clip_upload(
    attempt_id: uuid.UUID,
    data: ClipRequest,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
    s3=Depends(get_s3),
):
    attempt = session.get(Attempt, attempt_id)
    if attempt is None or attempt.user_id != user.id:
        raise HTTPException(404, "attempt not found")
    if not session.get(User, user.id).consent_rescore:
        raise HTTPException(403, "clip upload is opt-in: enable it in your profile first")
    key = f"clips/{user.id}/{attempt.id}.{'webm' if data.content_type == 'video/webm' else 'mp4'}"
    post = s3.generate_presigned_post(
        Bucket=get_settings().clips_bucket,
        Key=key,
        Fields={"Content-Type": data.content_type},
        Conditions=[["content-length-range", 1, MAX_BYTES], {"Content-Type": data.content_type}],
        ExpiresIn=EXPIRES_IN,
    )
    expires = datetime.now(UTC) + RETENTION
    if attempt.clip is None:
        session.add(Clip(attempt_id=attempt.id, s3_key=key, status="uploaded", expires_at=expires))
    else:
        attempt.clip.s3_key, attempt.clip.status, attempt.clip.expires_at = key, "uploaded", expires
    return PresignedUpload(url=post["url"], fields=post["fields"], s3_key=key, expires_in=EXPIRES_IN)
