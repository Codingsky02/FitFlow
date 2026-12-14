from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# ============================================================
# PACKAGE SCHEMAS
# ============================================================


class PTPackageCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    total_sessions: int = Field(gt=0)
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    validity_days: int = Field(gt=0)


class PTPackageUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    total_sessions: int | None = Field(default=None, gt=0)
    price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    validity_days: int | None = Field(default=None, gt=0)


class PTPackageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    total_sessions: int
    price: Decimal
    validity_days: int
    is_active: bool
    created_at: datetime


# ============================================================
# SUBSCRIPTION SCHEMAS
# ============================================================

SubscriptionStatus = Literal["active", "completed", "expired", "cancelled"]


class PTSubscriptionCreate(BaseModel):
    member_id: int = Field(gt=0)
    trainer_id: int = Field(gt=0)
    package_id: int = Field(gt=0)
    start_date: date | None = None


class PTSubscriptionStatusUpdate(BaseModel):
    status: SubscriptionStatus


class PTSubscriptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    member_id: int
    trainer_id: int
    package_id: int
    total_sessions: int
    purchase_price: Decimal
    start_date: date
    expiry_date: date
    status: SubscriptionStatus
    created_at: datetime


# ============================================================
# SESSION SCHEMAS
# ============================================================

SessionStatus = Literal["scheduled", "completed", "cancelled", "missed"]


class PTSessionCreate(BaseModel):
    subscription_id: int = Field(gt=0)
    scheduled_at: datetime
    duration_minutes: int = Field(default=60, gt=0)
    notes: str | None = Field(default=None, max_length=500)


class PTSessionStatusUpdate(BaseModel):
    status: SessionStatus
    notes: str | None = Field(default=None, max_length=500)


class PTSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subscription_id: int
    trainer_id: int
    scheduled_at: datetime
    duration_minutes: int
    status: SessionStatus
    notes: str | None
    created_at: datetime


# ============================================================
# ANALYTICS SCHEMAS
# ============================================================


class PTSessionAnalyticsResponse(BaseModel):
    subscription_id: int
    total_sessions: int
    completed_sessions: int
    remaining_sessions: int
