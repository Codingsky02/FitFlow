from fastapi import APIRouter, Depends, HTTPException, Query

from backend.api.routes.auth import get_current_admin
from backend.schemas.auth import AdminResponse

from backend.schemas.expense import (
    ExpenseCreate,
    ExpenseUpdate,
    ExpenseResponse,
    ExpenseTotalResponse,
    CategoryExpenseResponse,
)

from services.expense_service import (
    create_expense,
    get_expense_by_id,
    get_all_expenses,
    search_expenses,
    update_expense,
    get_total_expenses,
    get_category_expense_total,
)

router = APIRouter(
    prefix="/expenses",
    tags=["Expenses"],
)


def handle_service_error(error: ValueError):
    message = str(error)

    if "not found" in message.lower():
        raise HTTPException(status_code=404, detail=message)

    raise HTTPException(status_code=400, detail=message)


@router.post(
    "/",
    response_model=ExpenseResponse,
    status_code=201,
)
def create_expense_endpoint(
    data: ExpenseCreate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return create_expense(
            title=data.title,
            category=data.category,
            amount=data.amount,
            payment_method=data.payment_method,
            expense_date=data.expense_date,
            notes=data.notes,
        )
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/",
    response_model=list[ExpenseResponse],
)
def list_expenses(
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_all_expenses(
            limit=limit,
            offset=offset,
        )
    except ValueError as error:
        handle_service_error(error)


# Search route must be before /{expense_id}
@router.get(
    "/search",
    response_model=list[ExpenseResponse],
)
def search_expenses_endpoint(
    query: str = Query(min_length=1, max_length=150),
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return search_expenses(query)
    except ValueError as error:
        handle_service_error(error)


# Analytics routes must be before /{expense_id}
@router.get(
    "/analytics/total",
    response_model=ExpenseTotalResponse,
)
def total_expenses_endpoint(
    current_admin: AdminResponse = Depends(get_current_admin),
):
    return {"total_expenses": get_total_expenses()}


@router.get(
    "/analytics/category",
    response_model=CategoryExpenseResponse,
)
def category_expenses_endpoint(
    category: str = Query(min_length=1, max_length=50),
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        total = get_category_expense_total(category)

        return {
            "category": category.strip(),
            "total": total,
        }
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/{expense_id}",
    response_model=ExpenseResponse,
)
def expense_details(
    expense_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        expense = get_expense_by_id(expense_id)
    except ValueError as error:
        handle_service_error(error)

    if expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found.",
        )

    return expense


@router.patch(
    "/{expense_id}",
    response_model=ExpenseResponse,
)
def update_expense_endpoint(
    expense_id: int,
    data: ExpenseUpdate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="At least one field must be provided.",
        )

    try:
        return update_expense(
            expense_id=expense_id,
            **updates,
        )
    except ValueError as error:
        handle_service_error(error)
