
from decimal import Decimal, InvalidOperation

from sqlalchemy import select, or_

from database.connection import SessionLocal
from database.models import MembershipPlan


# ============================================================
# VALIDATION HELPERS
# ============================================================

def _normalize_text(value):
    if isinstance(value, str):
        value = value.strip()
        return value or None

    return value


def _validate_decimal(value, field_name, maximum):
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a valid number.")

    try:
        value = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field_name} must be a valid number.")

    if not value.is_finite():
        raise ValueError(f"{field_name} must be finite.")

    if value < 0:
        raise ValueError(f"{field_name} cannot be negative.")

    if value > maximum:
        raise ValueError(f"{field_name} exceeds the maximum allowed value.")

    return value.quantize(Decimal("0.01"))


def _validate_plan_data(
    name,
    plan_type,
    duration_days,
    price,
    discount_percentage,
    description
):
    name = _normalize_text(name)
    description = _normalize_text(description)

    if not name:
        raise ValueError("Plan name is required.")

    if len(name) > 100:
        raise ValueError("Plan name cannot exceed 100 characters.")

    if description and len(description) > 500:
        raise ValueError("Description cannot exceed 500 characters.")

    if plan_type not in ("standard", "custom"):
        raise ValueError("Plan type must be standard or custom.")

    if (
        isinstance(duration_days, bool)
        or not isinstance(duration_days, int)
        or duration_days <= 0
    ):
        raise ValueError("Duration must be a positive whole number.")

    price = _validate_decimal(
        price, "Price", Decimal("99999999.99")
    )

    discount_percentage = _validate_decimal(
        discount_percentage, "Discount percentage", Decimal("100.00")
    )

    return (
        name,
        plan_type,
        duration_days,
        price,
        discount_percentage,
        description
    )


# ============================================================
# CREATE PLAN
# ============================================================

def create_plan(
    name,
    duration_days,
    price,
    plan_type="standard",
    discount_percentage=Decimal("0.00"),
    description=None
):
    data = _validate_plan_data(
        name,
        plan_type,
        duration_days,
        price,
        discount_percentage,
        description
    )

    name, plan_type, duration_days, price, discount_percentage, description = data

    with SessionLocal() as session:
        plan = MembershipPlan(
            name=name,
            plan_type=plan_type,
            duration_days=duration_days,
            price=price,
            discount_percentage=discount_percentage,
            description=description,
            is_active=True
        )

        session.add(plan)
        session.commit()
        session.refresh(plan)

        return plan


# ============================================================
# GET PLAN BY ID
# ============================================================

def get_plan_by_id(plan_id):
    with SessionLocal() as session:
        return session.get(MembershipPlan, plan_id)


# ============================================================
# GET ALL PLANS
# ============================================================

def get_all_plans(active_only=True, limit=100, offset=0):
    if (
        isinstance(limit, bool)
        or isinstance(offset, bool)
        or not isinstance(limit, int)
        or not isinstance(offset, int)
        or limit < 1
        or offset < 0
    ):
        raise ValueError("Invalid pagination values.")

    with SessionLocal() as session:
        query = select(MembershipPlan)

        if active_only:
            query = query.where(
                MembershipPlan.is_active.is_(True)
            )

        query = (
            query
            .order_by(MembershipPlan.id.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(session.scalars(query).all())


# ============================================================
# SEARCH PLANS
# ============================================================

def search_plans(search_text, active_only=True):
    search_text = _normalize_text(search_text)

    if not search_text:
        return []

    pattern = f"%{search_text}%"

    with SessionLocal() as session:
        query = select(MembershipPlan).where(
            or_(
                MembershipPlan.name.ilike(pattern),
                MembershipPlan.description.ilike(pattern),
                MembershipPlan.plan_type.ilike(pattern)
            )
        )

        if active_only:
            query = query.where(
                MembershipPlan.is_active.is_(True)
            )

        query = query.order_by(MembershipPlan.id.desc())

        return list(session.scalars(query).all())


# ============================================================
# UPDATE PLAN
# ============================================================

def update_plan(plan_id, **updates):
    allowed_fields = {
        "name",
        "description",
        "plan_type",
        "duration_days",
        "price",
        "discount_percentage"
    }

    if not updates:
        raise ValueError("No update information provided.")

    invalid_fields = set(updates) - allowed_fields

    if invalid_fields:
        raise ValueError(
            f"Invalid fields: {', '.join(sorted(invalid_fields))}"
        )

    with SessionLocal() as session:
        plan = session.get(MembershipPlan, plan_id)

        if plan is None:
            raise ValueError("Membership plan not found.")

        values = {
            "name": updates.get("name", plan.name),
            "plan_type": updates.get("plan_type", plan.plan_type),
            "duration_days": updates.get("duration_days", plan.duration_days),
            "price": updates.get("price", plan.price),
            "discount_percentage": updates.get(
                "discount_percentage", plan.discount_percentage
            ),
            "description": updates.get("description", plan.description)
        }

        data = _validate_plan_data(**values)

        (
            name,
            plan_type,
            duration_days,
            price,
            discount_percentage,
            description
        ) = data

        plan.name = name
        plan.plan_type = plan_type
        plan.duration_days = duration_days
        plan.price = price
        plan.discount_percentage = discount_percentage
        plan.description = description

        session.commit()
        session.refresh(plan)

        return plan


# ============================================================
# DEACTIVATE PLAN
# ============================================================

def deactivate_plan(plan_id):
    with SessionLocal() as session:
        plan = session.get(MembershipPlan, plan_id)

        if plan is None:
            raise ValueError("Membership plan not found.")

        if not plan.is_active:
            return plan

        plan.is_active = False

        session.commit()
        session.refresh(plan)

        return plan
