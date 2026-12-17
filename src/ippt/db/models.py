"""Postgres tables (SPEC §11). JSON is JSONB on Postgres and plain JSON on SQLite, so tests need no server."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Index, Integer, String, Uuid
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

Json = JSON().with_variant(JSONB(), "postgresql")
StrList = JSON().with_variant(ARRAY(String()), "postgresql")


def _now() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    cognito_sub: Mapped[str] = mapped_column(String(64), unique=True)
    birth_year: Mapped[int | None] = mapped_column(Integer)
    consent_rescore: Mapped[bool] = mapped_column(Boolean, default=False)
    consent_training: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    attempts: Mapped[list["Attempt"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class Attempt(Base):
    __tablename__ = "attempts"
    __table_args__ = (Index("ix_attempts_user_started", "user_id", "started_at"),)
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    station: Mapped[str] = mapped_column(String(16))
    valid_reps: Mapped[int] = mapped_column(Integer, default=0)
    no_counts: Mapped[int] = mapped_column(Integer, default=0)
    unclear_reps: Mapped[int] = mapped_column(Integer, default=0)
    station_points: Mapped[int | None] = mapped_column(Integer)
    camera_angle: Mapped[str | None] = mapped_column(String(16))
    model_versions: Mapped[dict] = mapped_column(Json, default=dict)
    source: Mapped[str] = mapped_column(String(16), default="live")
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    user: Mapped[User] = relationship(back_populates="attempts")
    reps: Mapped[list["Rep"]] = relationship(
        back_populates="attempt", cascade="all, delete-orphan", order_by="Rep.rep_no"
    )
    clip: Mapped["Clip | None"] = relationship(back_populates="attempt", cascade="all, delete-orphan")


class Rep(Base):
    __tablename__ = "reps"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    attempt_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("attempts.id", ondelete="CASCADE"))
    rep_no: Mapped[int] = mapped_column(Integer)
    result: Mapped[str] = mapped_column(String(16))
    reasons: Mapped[list[str]] = mapped_column(StrList, default=list)
    measurements: Mapped[dict] = mapped_column(Json, default=dict)
    judge: Mapped[str] = mapped_column(String(16), default="rules")
    shadow_result: Mapped[dict | None] = mapped_column(Json)
    start_ms: Mapped[int] = mapped_column(Integer)
    end_ms: Mapped[int] = mapped_column(Integer)
    attempt: Mapped[Attempt] = relationship(back_populates="reps")


class Clip(Base):
    __tablename__ = "clips"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    attempt_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("attempts.id", ondelete="CASCADE"), unique=True)
    s3_key: Mapped[str] = mapped_column(String(256))
    status: Mapped[str] = mapped_column(String(16), default="uploaded")
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    attempt: Mapped[Attempt] = relationship(back_populates="clip")
