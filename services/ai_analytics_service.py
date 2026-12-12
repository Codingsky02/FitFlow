
from datetime import date

from sqlalchemy import select, func

from database.connection import SessionLocal
from database.models import (
    Member,
    Trainer,
    Membership,
    MembershipPlan,
    PersonalTrainingSubscription,
    PersonalTrainingSession,
)

from services.attendance_service import get_daily_attendance_count
from services.financial_analytics_service import (
    get_monthly_financial_summary,
)


# ============================================================
# MEMBER ANALYTICS
# ============================================================

def get_active_member_count():
    with SessionLocal() as session:
        count = session.scalar(
            select(func.count(Member.id)).where(
                Member.is_active.is_(True)
            )
        )

    return int(count or 0)


# ============================================================
# TRAINER ANALYTICS
# ============================================================

def get_active_trainer_count():
    with SessionLocal() as session:
        count = session.scalar(
            select(func.count(Trainer.id)).where(
                Trainer.is_active.is_(True)
            )
        )

    return int(count or 0)


# ============================================================
# MEMBERSHIP ANALYTICS
# ============================================================

def get_active_membership_count():
    with SessionLocal() as session:
        count = session.scalar(
            select(func.count(Membership.id)).where(
                Membership.status == "active"
            )
        )

    return int(count or 0)


def get_membership_status_summary():
    statuses = [
        "pending",
        "active",
        "expired",
        "frozen",
        "cancelled",
    ]

    with SessionLocal() as session:
        rows = session.execute(
            select(
                Membership.status,
                func.count(Membership.id),
            ).group_by(Membership.status)
        ).all()

    result = {status: 0 for status in statuses}

    for status, count in rows:
        if status in result:
            result[status] = int(count)

    return result


def get_active_plan_count():
    with SessionLocal() as session:
        count = session.scalar(
            select(func.count(MembershipPlan.id)).where(
                MembershipPlan.is_active.is_(True)
            )
        )

    return int(count or 0)


# ============================================================
# PERSONAL TRAINING ANALYTICS
# ============================================================

def get_personal_training_summary():

    subscription_statuses = [
        "active",
        "completed",
        "expired",
        "cancelled",
    ]

    session_statuses = [
        "scheduled",
        "completed",
        "cancelled",
        "missed",
    ]

    with SessionLocal() as session:

        subscription_rows = session.execute(
            select(
                PersonalTrainingSubscription.status,
                func.count(PersonalTrainingSubscription.id),
            ).group_by(PersonalTrainingSubscription.status)
        ).all()

        session_rows = session.execute(
            select(
                PersonalTrainingSession.status,
                func.count(PersonalTrainingSession.id),
            ).group_by(PersonalTrainingSession.status)
        ).all()

    subscriptions = {
        status: 0 for status in subscription_statuses
    }

    sessions = {
        status: 0 for status in session_statuses
    }

    for status, count in subscription_rows:
        if status in subscriptions:
            subscriptions[status] = int(count)

    for status, count in session_rows:
        if status in sessions:
            sessions[status] = int(count)

    return {
        "subscriptions": subscriptions,
        "sessions": sessions,
        "total_subscriptions": sum(subscriptions.values()),
        "total_sessions": sum(sessions.values()),
        "active_subscriptions": subscriptions["active"],
        "completed_sessions": sessions["completed"],
    }


# ============================================================
# FINANCIAL ANALYTICS
# ============================================================

def get_current_month_financial_summary():

    today = date.today()

    data = get_monthly_financial_summary(
        today.year,
        today.month,
    )

    return {
        "year": int(data["year"]),
        "month": int(data["month"]),
        "revenue": float(data["revenue"]),
        "expenses": float(data["expenses"]),
        "net_profit": float(data["net_profit"]),
    }


# ============================================================
# ATTENDANCE ANALYTICS
# ============================================================

def get_today_attendance_summary():

    today = date.today()

    count = get_daily_attendance_count(today)

    return {
        "date": today.isoformat(),
        "total_check_ins": int(count),
    }


# ============================================================
# COMPLETE DASHBOARD SUMMARY
# ============================================================

def get_dashboard_summary():

    return {
        "active_members": get_active_member_count(),
        "active_trainers": get_active_trainer_count(),
        "active_memberships": get_active_membership_count(),
        "active_plans": get_active_plan_count(),
        "membership_status": get_membership_status_summary(),
        "today_attendance": get_today_attendance_summary(),
        "financial_summary": get_current_month_financial_summary(),
        "personal_training": get_personal_training_summary(),
    }
