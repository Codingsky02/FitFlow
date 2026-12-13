from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class TrainerCreate(BaseModel):
    full_name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=1, max_length=20)
    email: str | None = Field(default=None, max_length=255)
    specialization: str | None = Field(default=None, max_length=150)
    salary: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=10,
        decimal_places=2,
    )


class TrainerUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=255)
    specialization: str | None = Field(default=None, max_length=150)
    salary: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=10,
        decimal_places=2,
    )


class TrainerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    phone: str
    email: str | None
    specialization: str | None
    salary: Decimal | None
    joining_date: datetime
    is_active: bool
