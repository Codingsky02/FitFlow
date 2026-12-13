from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

PaymentMethod = Literal[
    "cash",
    "upi",
    "card",
    "bank_transfer",
    "online",
]

PaymentStatus = Literal[
    "pending",
    "completed",
    "failed",
    "refunded",
]


class PaymentCreate(BaseModel):
    member_id: int = Field(gt=0)
    amount: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
    )

    payment_method: PaymentMethod

    membership_id: int | None = Field(default=None, gt=0)

    personal_training_subscription_id: int | None = Field(
        default=None,
        gt=0,
    )

    payment_status: PaymentStatus = "completed"

    transaction_reference: str | None = Field(
        default=None,
        max_length=150,
    )

    notes: str | None = Field(
        default=None,
        max_length=500,
    )


class PaymentStatusUpdate(BaseModel):
    payment_status: PaymentStatus


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    member_id: int
    membership_id: int | None
    personal_training_subscription_id: int | None
    amount: Decimal
    payment_method: PaymentMethod
    payment_status: PaymentStatus
    transaction_reference: str | None
    payment_date: datetime
    notes: str | None
