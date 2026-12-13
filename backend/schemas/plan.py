from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PlanCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    duration_days: int = Field(gt=0)
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    plan_type: Literal["standard", "custom"] = "standard"
    discount_percentage: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2,
    )
    description: str | None = Field(default=None, max_length=500)


class PlanUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=100)
    duration_days: int | None = Field(default=None, gt=0)
    price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    plan_type: Literal["standard", "custom"] | None = None
    discount_percentage: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2,
    )
    description: str | None = Field(default=None, max_length=500)


class PlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    plan_type: str
    duration_days: int
    price: Decimal
    discount_percentage: Decimal
    description: str | None
    is_active: bool
