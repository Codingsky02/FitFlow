
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from sqlalchemy import select

from database.connection import SessionLocal
from database.models import Member, MembershipPlan, Membership


# ============================================================
# VALIDATION HELPERS
# ============================================================

VALID_STATUSES = {
    "pending",
    "active",
    "expired",
    "frozen",
    "cancelled"
}


def _validate_date(value, field_name):
    if not isinstance(value, date):
        raise ValueError(f"{field_name} must be a valid date.")

    return value


def _validate_discount(discount_amount, original_price):
    if isinstance(discount_amount, bool):
        raise ValueError("Discount must be a valid number.")

    try:
        discount_amount = Decimal(str(discount_amount))
    except (InvalidOperation, ValueError):
        raise ValueError("Discount must be a valid number.")

    if not discount_amount.is_finite():
        raise ValueError("Discount must be finite.")

    if discount_amount < 0:
        raise ValueError("Discount cannot be negative.")

    if discount_amount > original_price:
        raise ValueError("Discount cannot exceed original price.")

    return discount_amount.quantize(Decimal("0.01"))


# ============================================================
# CREATE MEMBERSHIP
# ============================================================

def create_membership(member_id, plan_id, start_date, discount_amount=None):

    start_date = _validate_date(start_date, "Start date")

    with SessionLocal() as session:

        member = session.get(Member, member_id)

        if member is None:
            raise ValueError("Member not found.")

        if not member.is_active:
            raise ValueError("Cannot assign membership to an inactive member.")

        plan = session.get(MembershipPlan, plan_id)

        if plan is None:
            raise ValueError("Membership plan not found.")

        if not plan.is_active:
            raise ValueError("Cannot assign an inactive membership plan.")

        original_price = Decimal(str(plan.price))

        if discount_amount is None:
            discount_amount = (
                original_price *
                Decimal(str(plan.discount_percentage)) /
                Decimal("100")
            )

        discount_amount = _validate_discount(
            discount_amount,
            original_price
        )

        final_price = (
            original_price - discount_amount
        ).quantize(Decimal("0.01"))

        end_date = start_date + timedelta(
            days=plan.duration_days - 1
        )

        status = "active" if start_date <= date.today() else "pending"

        membership = Membership(
            member_id=member_id,
            plan_id=plan_id,
            start_date=start_date,
            end_date=end_date,
            original_price=original_price,
            discount_amount=discount_amount,
            final_price=final_price,
            status=status
        )

        session.add(membership)
        session.commit()
        session.refresh(membership)

        return membership


# ============================================================
# GET MEMBERSHIP BY ID
# ============================================================

def get_membership_by_id(membership_id):

    with SessionLocal() as session:
        return session.get(Membership, membership_id)


# ============================================================
# GET ALL MEMBERSHIPS
# ============================================================

def get_all_memberships(
    status=None,
    limit=100,
    offset=0
):

    if (
        isinstance(limit, bool)
        or isinstance(offset, bool)
        or not isinstance(limit, int)
        or not isinstance(offset, int)
        or limit < 1
        or offset < 0
    ):
        raise ValueError("Invalid pagination values.")

    if status is not None and status not in VALID_STATUSES:
        raise ValueError("Invalid membership status.")

    with SessionLocal() as session:

        query = select(Membership)

        if status:
            query = query.where(Membership.status == status)

        query = (
            query
            .order_by(Membership.id.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(session.scalars(query).all())


# ============================================================
# GET MEMBERSHIPS OF A MEMBER
# ============================================================

def get_member_memberships(member_id):

    with SessionLocal() as session:

        member = session.get(Member, member_id)

        if member is None:
            raise ValueError("Member not found.")

        query = (
            select(Membership)
            .where(Membership.member_id == member_id)
            .order_by(Membership.id.desc())
        )

        return list(session.scalars(query).all())


# ============================================================
# UPDATE MEMBERSHIP STATUS
# ============================================================

def update_membership_status(membership_id, status):

    if status not in VALID_STATUSES:
        raise ValueError("Invalid membership status.")

    with SessionLocal() as session:

        membership = session.get(Membership, membership_id)

        if membership is None:
            raise ValueError("Membership not found.")

        membership.status = status

        session.commit()
        session.refresh(membership)

        return membership
