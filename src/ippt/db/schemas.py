"""Pydantic models shared by the API and the re-score Lambda; FastAPI turns them into the OpenAPI schema."""

import uuid
from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ippt.common.config import Station


class RepIn(BaseModel):
    rep_no: int = Field(ge=0)
    result: Literal["valid", "no_count", "unclear"]
    reasons: list[str] = []
    measurements: dict[str, float] = {}
    judge: Literal["rules", "learned"] = "rules"
    shadow_result: dict | None = None
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)


class RepOut(RepIn):
    model_config = ConfigDict(from_attributes=True)


class AttemptCreate(BaseModel):
    station: Station
    reps: list[RepIn] = Field(max_length=500)
    camera_angle: Literal["side", "diagonal"] | None = None
    model_versions: dict[str, str] = {}
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class AttemptSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    station: Station
    valid_reps: int
    no_counts: int
    station_points: int | None
    source: str
    started_at: datetime


class AttemptOut(AttemptSummary):
    unclear_reps: int
    camera_angle: str | None
    model_versions: dict


class AttemptDetail(AttemptOut):
    reps: list[RepOut]


class Page[T](BaseModel):
    items: list[T]
    next_cursor: str | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    birth_year: int | None
    consent_rescore: bool
    consent_training: bool
    created_at: datetime


class UserUpdate(BaseModel):
    birth_year: int | None = Field(default=None, ge=1900, le=datetime.now(UTC).year)
    consent_rescore: bool | None = None
    consent_training: bool | None = None


class ClipRequest(BaseModel):
    content_type: Literal["video/webm", "video/mp4"] = "video/webm"


class PresignedUpload(BaseModel):
    url: str
    fields: dict[str, str]
    s3_key: str
    expires_in: int


class Health(BaseModel):
    status: Literal["ok", "degraded"]
    db: bool
    version: str
