from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from ippt import __version__
from ippt.db.schemas import Health
from services.api.deps import get_session

router = APIRouter(tags=["health"])


@router.get("/health", response_model=Health)
def health(session: Session = Depends(get_session)):
    try:
        session.execute(text("SELECT 1"))
        db = True
    except Exception:
        db = False
    return Health(status="ok" if db else "degraded", db=db, version=__version__)
