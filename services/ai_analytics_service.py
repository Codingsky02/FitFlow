
from datetime import date, datetime, timedelta

from sqlalchemy import select, func

from database.connection import SessionLocal
from database.models import (
    Member,
    Trainer,
    Membership,
    MembershipPlan,
    PersonalTrainingSubscription,
    PersonalTrainingSession,
    Attendance,
    Payment,
    Expense,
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
# GYM HEALTH SCORE CONFIGURATION
# ============================================================

HEALTH_WEIGHTS = {
    "financial": 35,
    "membership": 30,
    "attendance": 20,
    "personal_training": 15,
}


def _clamp_score(value):

    return round(
        max(0, min(100, float(value))),
        2
    )


def _health_component(score, weight, metrics):

    return {
        "score": _clamp_score(score),
        "weight": weight,
        "available": True,
        "metrics": metrics,
    }


def _unavailable_component(weight, reason):

    return {
        "score": None,
        "weight": weight,
        "available": False,
        "reason": reason,
        "metrics": {},
    }


# ============================================================
# 1. FINANCIAL HEALTH
# ============================================================

def get_financial_health_score():

    today = date.today()

    month_start = date(
        today.year,
        today.month,
        1
    )

    next_month = (
        date(today.year + 1, 1, 1)
        if today.month == 12
        else date(today.year, today.month + 1, 1)
    )

    start_datetime = datetime.combine(
        month_start,
        datetime.min.time()
    )

    end_datetime = datetime.combine(
        next_month,
        datetime.min.time()
    )

    with SessionLocal() as session:

        payment_count = session.scalar(
            select(func.count(Payment.id)).where(
                Payment.payment_status == "completed",
                Payment.payment_date >= start_datetime,
                Payment.payment_date < end_datetime,
            )
        )

        expense_count = session.scalar(
            select(func.count(Expense.id)).where(
                Expense.expense_date >= start_datetime,
                Expense.expense_date < end_datetime,
            )
        )

    if not payment_count and not expense_count:

        return _unavailable_component(
            HEALTH_WEIGHTS["financial"],
            "No financial records available this month."
        )

    financial = get_current_month_financial_summary()

    revenue = financial["revenue"]
    expenses = financial["expenses"]
    profit = financial["net_profit"]

    if revenue <= 0:

        score = 0 if expenses > 0 else 50
        margin = None

    else:

        margin = (profit / revenue) * 100

        score = 50 + (margin / 30) * 50

    return _health_component(
        score,
        HEALTH_WEIGHTS["financial"],
        {
            "revenue": revenue,
            "expenses": expenses,
            "net_profit": profit,
            "profit_margin_percentage": (
                round(margin, 2)
                if margin is not None
                else None
            ),
            "period": today.strftime("%B %Y"),
        }
    )


# ============================================================
# 2. MEMBERSHIP HEALTH
# ============================================================

def get_membership_health_score():

    today = date.today()

    with SessionLocal() as session:

        rows = session.execute(
            select(
                Membership.status,
                func.count(Membership.id)
            ).group_by(Membership.status)
        ).all()

    counts = {
        "pending": 0,
        "active": 0,
        "expired": 0,
        "frozen": 0,
        "cancelled": 0,
    }

    for status, count in rows:

        if status in counts:
            counts[status] = int(count)

    eligible = (
        counts["active"]
        + counts["expired"]
        + counts["frozen"]
        + counts["cancelled"]
    )

    if eligible == 0:

        return _unavailable_component(
            HEALTH_WEIGHTS["membership"],
            "No membership records available."
        )

    score = (
        counts["active"] / eligible
    ) * 100

    return _health_component(
        score,
        HEALTH_WEIGHTS["membership"],
        {
            "active": counts["active"],
            "expired": counts["expired"],
            "frozen": counts["frozen"],
            "cancelled": counts["cancelled"],
            "pending": counts["pending"],
            "total_eligible": eligible,
            "as_of": today.isoformat(),
        }
    )


# ============================================================
# 3. ATTENDANCE HEALTH
# ============================================================

def get_attendance_health_score():

    today = date.today()

    start_date = today - timedelta(days=29)

    start_datetime = datetime.combine(
        start_date,
        datetime.min.time()
    )

    end_datetime = datetime.combine(
        today + timedelta(days=1),
        datetime.min.time()
    )

    with SessionLocal() as session:

        active_members = session.scalar(
            select(func.count(Member.id)).where(
                Member.is_active.is_(True)
            )
        )

        check_ins = session.scalar(
            select(func.count(Attendance.id)).where(
                Attendance.check_in >= start_datetime,
                Attendance.check_in < end_datetime,
            )
        )

    active_members = int(active_members or 0)
    check_ins = int(check_ins or 0)

    if active_members == 0:

        return _unavailable_component(
            HEALTH_WEIGHTS["attendance"],
            "No active members available."
        )

    # Initial benchmark:
    # 8 visits per active member in 30 days.

    target_check_ins = active_members * 8

    score = min(
        100,
        (check_ins / target_check_ins) * 100
    )

    return _health_component(
        score,
        HEALTH_WEIGHTS["attendance"],
        {
            "active_members": active_members,
            "check_ins_last_30_days": check_ins,
            "target_check_ins": target_check_ins,
            "period_days": 30,
        }
    )


# ============================================================
# 4. PERSONAL TRAINING HEALTH
# ============================================================

def get_pt_health_score():

    with SessionLocal() as session:

        rows = session.execute(
            select(
                PersonalTrainingSession.status,
                func.count(PersonalTrainingSession.id)
            ).group_by(PersonalTrainingSession.status)
        ).all()

    counts = {
        "scheduled": 0,
        "completed": 0,
        "cancelled": 0,
        "missed": 0,
    }

    for status, count in rows:

        if status in counts:
            counts[status] = int(count)

    evaluated_sessions = (
        counts["completed"]
        + counts["missed"]
    )

    if evaluated_sessions == 0:

        return _unavailable_component(
            HEALTH_WEIGHTS["personal_training"],
            "No completed or missed PT sessions available."
        )

    score = (
        counts["completed"] / evaluated_sessions
    ) * 100

    return _health_component(
        score,
        HEALTH_WEIGHTS["personal_training"],
        {
            "completed": counts["completed"],
            "missed": counts["missed"],
            "scheduled": counts["scheduled"],
            "cancelled": counts["cancelled"],
            "evaluated_sessions": evaluated_sessions,
        }
    )


# ============================================================
# COMPLETE GYM HEALTH SCORE
# ============================================================

def get_gym_health_score():

    components = {
        "financial": get_financial_health_score(),
        "membership": get_membership_health_score(),
        "attendance": get_attendance_health_score(),
        "personal_training": get_pt_health_score(),
    }

    available = {
        name: data
        for name, data in components.items()
        if data["available"]
    }

    if not available:

        return {
            "overall_score": None,
            "status": "insufficient_data",
            "available_components": 0,
            "total_components": len(components),
            "components": components,
            "message": (
                "Not enough data to calculate gym health."
            ),
        }

    available_weight = sum(
        item["weight"]
        for item in available.values()
    )

    weighted_score = sum(
        item["score"] * item["weight"]
        for item in available.values()
    )

    overall_score = round(
        weighted_score / available_weight,
        2
    )

    if overall_score >= 80:
        status = "excellent"

    elif overall_score >= 65:
        status = "good"

    elif overall_score >= 45:
        status = "needs_attention"

    else:
        status = "critical"

    return {
        "overall_score": overall_score,
        "status": status,
        "available_components": len(available),
        "total_components": len(components),
        "available_weight": available_weight,
        "components": components,
        "message": (
            "Gym health score calculated successfully."
        ),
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
