from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    category: str = Field(min_length=1, max_length=50)
    amount: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    payment_method: str = Field(min_length=1, max_length=30)
    expense_date: datetime | None = None
    notes: str | None = Field(default=None, max_length=500)


class ExpenseUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=150)
    category: str | None = Field(default=None, max_length=50)
    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    payment_method: str | None = Field(default=None, max_length=30)
    expense_date: datetime | None = None
    notes: str | None = Field(default=None, max_length=500)


class ExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: str
    amount: Decimal
    expense_date: datetime
    payment_method: str
    notes: str | None
    created_at: datetime


class ExpenseTotalResponse(BaseModel):
    total_expenses: Decimal


class CategoryExpenseResponse(BaseModel):
    category: str
    total: Decimal
