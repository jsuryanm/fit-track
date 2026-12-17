from collections.abc import Iterator
from functools import lru_cache

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ippt.db.models import User
from ippt.db.session import session_scope
from ippt.exceptions import AuthError
from ippt.settings import get_settings
from services.api.auth import Verifier

bearer = HTTPBearer(auto_error=False)


def get_session() -> Iterator[Session]:
    with session_scope() as session:
        yield session


@lru_cache
def get_verifier() -> Verifier:
    return Verifier(get_settings())


@lru_cache
def get_s3():
    import boto3

    return boto3.client("s3", region_name=get_settings().cognito_region)


def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: Session = Depends(get_session),
    verifier: Verifier = Depends(get_verifier),
) -> User:
    """The signed-in User; created on their first request."""
    if creds is None:
        raise HTTPException(401, "missing bearer token")
    try:
        sub = verifier.verify(creds.credentials)["sub"]
    except AuthError as e:
        raise HTTPException(401, str(e)) from e
    user = session.scalars(select(User).where(User.cognito_sub == sub)).first()
    if user is None:
        user = User(cognito_sub=sub)
        session.add(user)
        try:
            session.flush()
        except IntegrityError:  # two first requests raced; the other one won
            session.rollback()
            user = session.scalars(select(User).where(User.cognito_sub == sub)).one()
    return user
