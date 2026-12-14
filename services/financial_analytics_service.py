from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import select, func

from database.connection import SessionLocal
from database.models import Payment, Expense


def get_monthly_financial_summary(year, month):

    if isinstance(year, bool) or not isinstance(year, int):
        raise ValueError("Year must be an integer.")

    if isinstance(month, bool) or not isinstance(month, int):
        raise ValueError("Month must be an integer.")

    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12.")

    if not 1 <= year <= 9998:
        raise ValueError("Invalid year.")

    start_date = datetime(year, month, 1)

    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)

    with SessionLocal() as session:

        revenue_query = select(
            func.coalesce(
                func.sum(Payment.amount),
                Decimal("0.00"),
            )
        ).where(
            Payment.payment_status == "completed",
            Payment.payment_date >= start_date,
            Payment.payment_date < end_date,
        )

        expense_query = select(
            func.coalesce(
                func.sum(Expense.amount),
                Decimal("0.00"),
            )
        ).where(
            Expense.expense_date >= start_date,
            Expense.expense_date < end_date,
        )

        revenue = session.scalar(revenue_query)
        expenses = session.scalar(expense_query)

        revenue = Decimal(str(revenue or 0))
        expenses = Decimal(str(expenses or 0))

        return {
            "year": year,
            "month": month,
            "revenue": revenue,
            "expenses": expenses,
            "net_profit": revenue - expenses,
        }


def get_last_six_months_financial_data():

    today = date.today()
    results = []

    for offset in range(5, -1, -1):

        month = today.month - offset
        year = today.year

        while month <= 0:
            month += 12
            year -= 1

        summary = get_monthly_financial_summary(
            year,
            month,
        )

        results.append(
            {
                "label": date(year, month, 1).strftime("%b %Y"),
                "revenue": float(summary["revenue"]),
                "expenses": float(summary["expenses"]),
            }
        )

    return results


def get_monthly_expense_breakdown(year, month):

    if isinstance(year, bool) or not isinstance(year, int):
        raise ValueError("Invalid year.")

    if isinstance(month, bool) or not isinstance(month, int):
        raise ValueError("Invalid month.")

    if not 1 <= month <= 12:
        raise ValueError("Invalid month.")

    if not 1 <= year <= 9998:
        raise ValueError("Invalid year.")

    start_date = datetime(year, month, 1)

    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)

    with SessionLocal() as session:

        statement = (
            select(
                Expense.category,
                func.sum(Expense.amount).label("total"),
            )
            .where(
                Expense.expense_date >= start_date,
                Expense.expense_date < end_date,
            )
            .group_by(Expense.category)
            .order_by(func.sum(Expense.amount).desc())
        )

        rows = session.execute(statement).all()

        return [
            {
                "category": row.category,
                "amount": float(row.total),
            }
            for row in rows
        ]


def get_financial_summary():

    with SessionLocal() as session:

        revenue_query = select(
            func.coalesce(
                func.sum(Payment.amount),
                Decimal("0.00"),
            )
        ).where(Payment.payment_status == "completed")

        expense_query = select(
            func.coalesce(
                func.sum(Expense.amount),
                Decimal("0.00"),
            )
        )

        revenue = Decimal(str(session.scalar(revenue_query) or 0))

        expenses = Decimal(str(session.scalar(expense_query) or 0))

        return {
            "total_revenue": revenue,
            "total_expenses": expenses,
            "net_profit": revenue - expenses,
        }


def get_payment_method_breakdown():

    with SessionLocal() as session:

        statement = (
            select(
                Payment.payment_method,
                func.count(Payment.id).label("transaction_count"),
                func.sum(Payment.amount).label("total_amount"),
            )
            .where(Payment.payment_status == "completed")
            .group_by(Payment.payment_method)
            .order_by(func.sum(Payment.amount).desc())
        )

        rows = session.execute(statement).all()

        return [
            {
                "payment_method": row.payment_method,
                "transaction_count": row.transaction_count,
                "total_amount": Decimal(str(row.total_amount)),
            }
            for row in rows
        ]
