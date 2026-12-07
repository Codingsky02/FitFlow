
from decimal import Decimal, InvalidOperation

from sqlalchemy import select, func, or_

from database.connection import SessionLocal
from database.models import Expense


# ============================================================
# VALIDATION
# ============================================================

def _normalize_text(value, field_name, max_length, required=True):
    if value is None:
        if required:
            raise ValueError(f"{field_name} is required.")
        return None

    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")

    value = value.strip()

    if not value:
        if required:
            raise ValueError(f"{field_name} cannot be empty.")
        return None

    if len(value) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters."
        )

    return value


def _validate_amount(amount):
    if isinstance(amount, bool):
        raise ValueError("Amount must be a valid number.")

    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Amount must be a valid number.")

    if not amount.is_finite():
        raise ValueError("Amount must be finite.")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if amount > Decimal("99999999.99"):
        raise ValueError("Amount exceeds the allowed limit.")

    return amount.quantize(Decimal("0.01"))


def _validate_expense_id(expense_id):
    if (
        isinstance(expense_id, bool)
        or not isinstance(expense_id, int)
        or expense_id <= 0
    ):
        raise ValueError("Expense ID must be a positive integer.")


def _validate_expense_date(expense_date):
    from datetime import datetime

    if not isinstance(expense_date, datetime):
        raise ValueError("Expense date must be a datetime object.")

    return expense_date


# ============================================================
# CREATE EXPENSE
# ============================================================

def create_expense(
    title,
    category,
    amount,
    payment_method,
    expense_date=None,
    notes=None,
):
    title = _normalize_text(title, "Title", 150)
    category = _normalize_text(category, "Category", 50)
    amount = _validate_amount(amount)
    payment_method = _normalize_text(
        payment_method, "Payment method", 30
    )
    notes = _normalize_text(notes, "Notes", 500, required=False)

    if expense_date is not None:
        expense_date = _validate_expense_date(expense_date)

    with SessionLocal() as session:
        expense_data = {
            "title": title,
            "category": category,
            "amount": amount,
            "payment_method": payment_method,
            "notes": notes,
        }

        if expense_date is not None:
            expense_data["expense_date"] = expense_date

        expense = Expense(**expense_data)

        session.add(expense)
        session.commit()
        session.refresh(expense)

        return expense


# ============================================================
# GET EXPENSE BY ID
# ============================================================

def get_expense_by_id(expense_id):
    _validate_expense_id(expense_id)

    with SessionLocal() as session:
        return session.get(Expense, expense_id)


# ============================================================
# GET ALL EXPENSES
# ============================================================

def get_all_expenses(limit=100, offset=0):
    if (
        isinstance(limit, bool)
        or not isinstance(limit, int)
        or limit <= 0
    ):
        raise ValueError("Limit must be a positive integer.")

    if (
        isinstance(offset, bool)
        or not isinstance(offset, int)
        or offset < 0
    ):
        raise ValueError("Offset cannot be negative.")

    with SessionLocal() as session:
        statement = (
            select(Expense)
            .order_by(Expense.id.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(session.scalars(statement).all())


# ============================================================
# SEARCH EXPENSES
# ============================================================

def search_expenses(query):
    query = _normalize_text(query, "Search query", 150)

    with SessionLocal() as session:
        search_term = f"%{query}%"

        statement = (
            select(Expense)
            .where(
                or_(
                    Expense.title.ilike(search_term),
                    Expense.category.ilike(search_term),
                )
            )
            .order_by(Expense.id.desc())
        )

        return list(session.scalars(statement).all())


# ============================================================
# UPDATE EXPENSE
# ============================================================

def update_expense(
    expense_id,
    title=None,
    category=None,
    amount=None,
    payment_method=None,
    expense_date=None,
    notes=None,
):
    _validate_expense_id(expense_id)

    updates = {}

    if title is not None:
        updates["title"] = _normalize_text(title, "Title", 150)

    if category is not None:
        updates["category"] = _normalize_text(
            category, "Category", 50
        )

    if amount is not None:
        updates["amount"] = _validate_amount(amount)

    if payment_method is not None:
        updates["payment_method"] = _normalize_text(
            payment_method, "Payment method", 30
        )

    if expense_date is not None:
        updates["expense_date"] = _validate_expense_date(
            expense_date
        )

    if notes is not None:
        updates["notes"] = _normalize_text(
            notes, "Notes", 500, required=False
        )

    if not updates:
        raise ValueError("At least one field must be provided.")

    with SessionLocal() as session:
        expense = session.get(Expense, expense_id)

        if expense is None:
            raise ValueError("Expense not found.")

        for field, value in updates.items():
            setattr(expense, field, value)

        session.commit()
        session.refresh(expense)

        return expense


# ============================================================
# TOTAL EXPENSES
# ============================================================

def get_total_expenses():
    with SessionLocal() as session:
        statement = select(
            func.coalesce(
                func.sum(Expense.amount),
                Decimal("0.00"),
            )
        )

        return session.scalar(statement)


# ============================================================
# CATEGORY-WISE EXPENSE TOTAL
# ============================================================

def get_category_expense_total(category):
    category = _normalize_text(category, "Category", 50)

    with SessionLocal() as session:
        statement = select(
            func.coalesce(
                func.sum(Expense.amount),
                Decimal("0.00"),
            )
        ).where(
            func.lower(Expense.category) == category.lower()
        )

        return session.scalar(statement)
