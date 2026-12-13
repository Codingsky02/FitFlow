from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

MembershipStatus = Literal[
    "pending",
    "active",
    "expired",
    "frozen",
    "cancelled",
]


class MembershipCreate(BaseModel):
    member_id: int = Field(gt=0)
    plan_id: int = Field(gt=0)
    start_date: date
    discount_amount: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=10,
        decimal_places=2,
    )


class MembershipStatusUpdate(BaseModel):
    status: MembershipStatus


class MembershipResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    member_id: int
    plan_id: int
    start_date: date
    end_date: date
    original_price: Decimal
    discount_amount: Decimal
    final_price: Decimal
    status: MembershipStatus
