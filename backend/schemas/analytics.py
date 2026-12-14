from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class FinancialSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total_revenue: Decimal
    total_expenses: Decimal
    net_profit: Decimal


class MonthlyFinancialSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    year: int
    month: int = Field(ge=1, le=12)
    revenue: Decimal
    expenses: Decimal
    net_profit: Decimal


class SixMonthFinancialDataResponse(BaseModel):
    label: str
    revenue: float
    expenses: float


class ExpenseCategoryBreakdownResponse(BaseModel):
    category: str
    amount: float


class PaymentMethodBreakdownResponse(BaseModel):
    payment_method: str
    transaction_count: int
    total_amount: Decimal
