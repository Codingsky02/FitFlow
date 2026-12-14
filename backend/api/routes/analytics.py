
from fastapi import APIRouter, Depends, HTTPException, Query

from backend.api.routes.auth import get_current_admin
from backend.schemas.analytics import (
    FinancialSummaryResponse,
    MonthlyFinancialSummaryResponse,
    SixMonthFinancialDataResponse,
    ExpenseCategoryBreakdownResponse,
    PaymentMethodBreakdownResponse,
)
from services.financial_analytics_service import (
    get_financial_summary,
    get_monthly_financial_summary,
    get_last_six_months_financial_data,
    get_monthly_expense_breakdown,
    get_payment_method_breakdown,
)
from services.ai_analytics_service import (
    get_dashboard_summary,
    get_gym_health_score,
)

router = APIRouter(
    prefix="/analytics",
    tags=["Financial Analytics"],
)


@router.get("/dashboard/summary")
def dashboard_summary(
    admin=Depends(get_current_admin),
):
    return get_dashboard_summary()


@router.get("/dashboard/health")
def dashboard_health(
    admin=Depends(get_current_admin),
):
    return get_gym_health_score()


@router.get(
    "/financial/summary",
    response_model=FinancialSummaryResponse,
)
def financial_summary(
    admin=Depends(get_current_admin),
):
    return get_financial_summary()


@router.get(
    "/financial/monthly",
    response_model=MonthlyFinancialSummaryResponse,
)
def monthly_financial_summary(
    year: int = Query(..., ge=1, le=9998),
    month: int = Query(..., ge=1, le=12),
    admin=Depends(get_current_admin),
):
    try:
        return get_monthly_financial_summary(year, month)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@router.get(
    "/financial/last-six-months",
    response_model=list[SixMonthFinancialDataResponse],
)
def last_six_months_financial_data(
    admin=Depends(get_current_admin),
):
    return get_last_six_months_financial_data()


@router.get(
    "/financial/expenses/breakdown",
    response_model=list[ExpenseCategoryBreakdownResponse],
)
def monthly_expense_breakdown(
    year: int = Query(..., ge=1, le=9998),
    month: int = Query(..., ge=1, le=12),
    admin=Depends(get_current_admin),
):
    try:
        return get_monthly_expense_breakdown(year, month)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@router.get(
    "/financial/payment-methods",
    response_model=list[PaymentMethodBreakdownResponse],
)
def payment_method_breakdown(
    admin=Depends(get_current_admin),
):
    return get_payment_method_breakdown()
