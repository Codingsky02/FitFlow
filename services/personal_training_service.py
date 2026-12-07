
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy import select, func

from database.connection import SessionLocal
from database.models import (
    Member,
    Trainer,
    PersonalTrainingPackage,
    PersonalTrainingSubscription,
    PersonalTrainingSession,
)


# ============================================================
# CONSTANTS
# ============================================================

SUBSCRIPTION_STATUSES = {
    "active", "completed", "expired", "cancelled"
}

SESSION_STATUSES = {
    "scheduled", "completed", "cancelled", "missed"
}


# ============================================================
# VALIDATION HELPERS
# ============================================================

def _validate_id(value, field_name="ID"):
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value <= 0
    ):
        raise ValueError(f"{field_name} must be a positive integer.")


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


def _validate_amount(value):
    if isinstance(value, bool):
        raise ValueError("Price must be a valid number.")

    try:
        value = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Price must be a valid number.")

    if not value.is_finite():
        raise ValueError("Price must be finite.")

    if value < 0:
        raise ValueError("Price cannot be negative.")

    if value > Decimal("99999999.99"):
        raise ValueError("Price exceeds the allowed limit.")

    return value.quantize(Decimal("0.01"))


def _validate_positive_integer(value, field_name):
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value <= 0
    ):
        raise ValueError(f"{field_name} must be a positive integer.")


def _validate_date(value, field_name):
    if not isinstance(value, date) or isinstance(value, datetime):
        raise ValueError(f"{field_name} must be a date object.")

    return value


def _validate_datetime(value, field_name):
    if not isinstance(value, datetime):
        raise ValueError(f"{field_name} must be a datetime object.")

    return value


def _normalize_notes(notes):
    return _normalize_text(
        notes, "Notes", 500, required=False
    )


# ============================================================
# PACKAGE MANAGEMENT
# ============================================================

def create_pt_package(
    name,
    total_sessions,
    price,
    validity_days,
    description=None,
):
    name = _normalize_text(name, "Package name", 100)
    description = _normalize_text(
        description, "Description", 500, required=False
    )
    _validate_positive_integer(total_sessions, "Total sessions")
    _validate_positive_integer(validity_days, "Validity days")
    price = _validate_amount(price)

    with SessionLocal() as session:
        package = PersonalTrainingPackage(
            name=name,
            description=description,
            total_sessions=total_sessions,
            price=price,
            validity_days=validity_days,
            is_active=True,
        )

        session.add(package)
        session.commit()
        session.refresh(package)

        return package


def get_pt_package_by_id(package_id):
    _validate_id(package_id, "Package ID")

    with SessionLocal() as session:
        return session.get(PersonalTrainingPackage, package_id)


def get_all_pt_packages(active_only=True):
    with SessionLocal() as session:
        statement = select(PersonalTrainingPackage)

        if active_only:
            statement = statement.where(
                PersonalTrainingPackage.is_active.is_(True)
            )

        statement = statement.order_by(
            PersonalTrainingPackage.id.desc()
        )

        return list(session.scalars(statement).all())


def search_pt_packages(query, active_only=True):
    query = _normalize_text(query, "Search query", 100)

    with SessionLocal() as session:
        statement = select(PersonalTrainingPackage).where(
            PersonalTrainingPackage.name.ilike(f"%{query}%")
        )

        if active_only:
            statement = statement.where(
                PersonalTrainingPackage.is_active.is_(True)
            )

        statement = statement.order_by(
            PersonalTrainingPackage.id.desc()
        )

        return list(session.scalars(statement).all())


def update_pt_package(
    package_id,
    name=None,
    total_sessions=None,
    price=None,
    validity_days=None,
    description=None,
):
    _validate_id(package_id, "Package ID")

    updates = {}

    if name is not None:
        updates["name"] = _normalize_text(
            name, "Package name", 100
        )

    if total_sessions is not None:
        _validate_positive_integer(total_sessions, "Total sessions")
        updates["total_sessions"] = total_sessions

    if price is not None:
        updates["price"] = _validate_amount(price)

    if validity_days is not None:
        _validate_positive_integer(validity_days, "Validity days")
        updates["validity_days"] = validity_days

    if description is not None:
        updates["description"] = _normalize_text(
            description, "Description", 500, required=False
        )

    if not updates:
        raise ValueError("At least one field must be provided.")

    with SessionLocal() as session:
        package = session.get(
            PersonalTrainingPackage, package_id
        )

        if package is None:
            raise ValueError("PT package not found.")

        for field, value in updates.items():
            setattr(package, field, value)

        session.commit()
        session.refresh(package)

        return package


def deactivate_pt_package(package_id):
    _validate_id(package_id, "Package ID")

    with SessionLocal() as session:
        package = session.get(
            PersonalTrainingPackage, package_id
        )

        if package is None:
            raise ValueError("PT package not found.")

        package.is_active = False

        session.commit()
        session.refresh(package)

        return package


# ============================================================
# SUBSCRIPTION MANAGEMENT
# ============================================================

def create_pt_subscription(
    member_id,
    trainer_id,
    package_id,
    start_date=None,
):
    _validate_id(member_id, "Member ID")
    _validate_id(trainer_id, "Trainer ID")
    _validate_id(package_id, "Package ID")

    if start_date is None:
        start_date = date.today()
    else:
        _validate_date(start_date, "Start date")

    with SessionLocal() as session:
        member = session.get(Member, member_id)
        trainer = session.get(Trainer, trainer_id)
        package = session.get(
            PersonalTrainingPackage, package_id
        )

        if member is None:
            raise ValueError("Member not found.")

        if not member.is_active:
            raise ValueError("Inactive members cannot subscribe.")

        if trainer is None:
            raise ValueError("Trainer not found.")

        if not trainer.is_active:
            raise ValueError("Inactive trainers cannot be assigned.")

        if package is None:
            raise ValueError("PT package not found.")

        if not package.is_active:
            raise ValueError("Inactive PT packages cannot be purchased.")

        expiry_date = date.fromordinal(
            start_date.toordinal() + package.validity_days - 1
        )

        subscription = PersonalTrainingSubscription(
            member_id=member_id,
            trainer_id=trainer_id,
            package_id=package_id,
            total_sessions=package.total_sessions,
            purchase_price=package.price,
            start_date=start_date,
            expiry_date=expiry_date,
            status="active",
        )

        session.add(subscription)
        session.commit()
        session.refresh(subscription)

        return subscription


def get_pt_subscription_by_id(subscription_id):
    _validate_id(subscription_id, "Subscription ID")

    with SessionLocal() as session:
        return session.get(
            PersonalTrainingSubscription, subscription_id
        )


def get_all_pt_subscriptions(limit=100, offset=0):
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise ValueError("Offset must be a non-negative integer.")

    with SessionLocal() as session:
        statement = (
            select(PersonalTrainingSubscription)
            .order_by(PersonalTrainingSubscription.id.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(session.scalars(statement).all())


def get_member_pt_subscriptions(member_id):
    _validate_id(member_id, "Member ID")

    with SessionLocal() as session:
        statement = (
            select(PersonalTrainingSubscription)
            .where(
                PersonalTrainingSubscription.member_id == member_id
            )
            .order_by(PersonalTrainingSubscription.id.desc())
        )

        return list(session.scalars(statement).all())


def update_pt_subscription_status(subscription_id, status):
    _validate_id(subscription_id, "Subscription ID")

    status = _normalize_text(status, "Status", 20).lower()

    if status not in SUBSCRIPTION_STATUSES:
        raise ValueError("Invalid subscription status.")

    with SessionLocal() as session:
        subscription = session.get(
            PersonalTrainingSubscription, subscription_id
        )

        if subscription is None:
            raise ValueError("PT subscription not found.")

        if subscription.status in {"cancelled", "expired", "completed"}:
            raise ValueError(
                "This subscription is already in a final status."
            )

        if status == "completed":
            completed_count = session.scalar(
                select(func.count(PersonalTrainingSession.id)).where(
                    PersonalTrainingSession.subscription_id == subscription_id,
                    PersonalTrainingSession.status == "completed",
                )
            ) or 0

            if completed_count < subscription.total_sessions:
                raise ValueError(
                    "All subscription sessions must be completed first."
                )

        subscription.status = status

        session.commit()
        session.refresh(subscription)

        return subscription


# ============================================================
# SESSION MANAGEMENT
# ============================================================

def schedule_pt_session(
    subscription_id,
    scheduled_at,
    duration_minutes=60,
    notes=None,
):
    _validate_id(subscription_id, "Subscription ID")
    _validate_datetime(scheduled_at, "Scheduled time")
    _validate_positive_integer(duration_minutes, "Duration")
    notes = _normalize_notes(notes)

    with SessionLocal() as session:
        subscription = session.get(
            PersonalTrainingSubscription, subscription_id
        )

        if subscription is None:
            raise ValueError("PT subscription not found.")

        if subscription.status != "active":
            raise ValueError("Only active subscriptions can book sessions.")

        session_date = scheduled_at.date()

        if session_date < subscription.start_date:
            raise ValueError("Session is before the subscription start date.")

        if session_date > subscription.expiry_date:
            raise ValueError("Session is after the subscription expiry date.")

        reserved_count = session.scalar(
            select(func.count(PersonalTrainingSession.id)).where(
                PersonalTrainingSession.subscription_id == subscription_id,
                PersonalTrainingSession.status.in_(
                    ["scheduled", "completed"]
                ),
            )
        ) or 0

        if reserved_count >= subscription.total_sessions:
            raise ValueError("No remaining sessions in this subscription.")

        training_session = PersonalTrainingSession(
            subscription_id=subscription_id,
            trainer_id=subscription.trainer_id,
            scheduled_at=scheduled_at,
            duration_minutes=duration_minutes,
            status="scheduled",
            notes=notes,
        )

        session.add(training_session)
        session.commit()
        session.refresh(training_session)

        return training_session


def get_pt_session_by_id(session_id):
    _validate_id(session_id, "Session ID")

    with SessionLocal() as session:
        return session.get(PersonalTrainingSession, session_id)


def get_all_pt_sessions(limit=100, offset=0):
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise ValueError("Offset must be a non-negative integer.")

    with SessionLocal() as session:
        statement = (
            select(PersonalTrainingSession)
            .order_by(PersonalTrainingSession.scheduled_at.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(session.scalars(statement).all())


def get_subscription_pt_sessions(subscription_id):
    _validate_id(subscription_id, "Subscription ID")

    with SessionLocal() as session:
        statement = (
            select(PersonalTrainingSession)
            .where(
                PersonalTrainingSession.subscription_id == subscription_id
            )
            .order_by(PersonalTrainingSession.scheduled_at.asc())
        )

        return list(session.scalars(statement).all())


def update_pt_session_status(session_id, status, notes=None):
    _validate_id(session_id, "Session ID")

    status = _normalize_text(status, "Status", 20).lower()

    if status not in SESSION_STATUSES:
        raise ValueError("Invalid session status.")

    if notes is not None:
        notes = _normalize_notes(notes)

    with SessionLocal() as session:
        training_session = session.get(
            PersonalTrainingSession, session_id
        )

        if training_session is None:
            raise ValueError("PT session not found.")

        if training_session.status != "scheduled":
            raise ValueError(
                "Only scheduled sessions can change status."
            )

        subscription = session.get(
            PersonalTrainingSubscription,
            training_session.subscription_id,
        )

        if status == "completed":
            if subscription.status != "active":
                raise ValueError(
                    "Only active subscriptions can complete sessions."
                )

            completed_count = session.scalar(
                select(func.count(PersonalTrainingSession.id)).where(
                    PersonalTrainingSession.subscription_id
                    == subscription.id,
                    PersonalTrainingSession.status == "completed",
                )
            ) or 0

            if completed_count >= subscription.total_sessions:
                raise ValueError(
                    "All subscription sessions are already completed."
                )

        training_session.status = status

        if notes is not None:
            training_session.notes = notes

        session.flush()

        if status == "completed":
            new_completed_count = session.scalar(
                select(func.count(PersonalTrainingSession.id)).where(
                    PersonalTrainingSession.subscription_id
                    == subscription.id,
                    PersonalTrainingSession.status == "completed",
                )
            ) or 0

            if new_completed_count >= subscription.total_sessions:
                subscription.status = "completed"

        session.commit()
        session.refresh(training_session)

        return training_session


# ============================================================
# SESSION ANALYTICS
# ============================================================

def get_remaining_pt_sessions(subscription_id):
    _validate_id(subscription_id, "Subscription ID")

    with SessionLocal() as session:
        subscription = session.get(
            PersonalTrainingSubscription, subscription_id
        )

        if subscription is None:
            raise ValueError("PT subscription not found.")

        reserved_count = session.scalar(
            select(func.count(PersonalTrainingSession.id)).where(
                PersonalTrainingSession.subscription_id == subscription_id,
                PersonalTrainingSession.status.in_(
                    ["scheduled", "completed"]
                ),
            )
        ) or 0

        return max(subscription.total_sessions - reserved_count, 0)


def get_completed_pt_session_count(subscription_id):
    _validate_id(subscription_id, "Subscription ID")

    with SessionLocal() as session:
        subscription = session.get(
            PersonalTrainingSubscription, subscription_id
        )

        if subscription is None:
            raise ValueError("PT subscription not found.")

        return session.scalar(
            select(func.count(PersonalTrainingSession.id)).where(
                PersonalTrainingSession.subscription_id == subscription_id,
                PersonalTrainingSession.status == "completed",
            )
        ) or 0
