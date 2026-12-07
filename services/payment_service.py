
from decimal import Decimal, InvalidOperation

from sqlalchemy import select, func

from database.connection import SessionLocal
from database.models import (
    Member,
    Membership,
    PersonalTrainingSubscription,
    Payment,
)


VALID_METHODS = {
    "cash",
    "upi",
    "card",
    "bank_transfer",
    "online",
}

VALID_STATUSES = {
    "pending",
    "completed",
    "failed",
    "refunded",
}


def _validate_amount(amount):
    if isinstance(amount, bool):
        raise ValueError("Amount must be a valid number.")

    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        raise ValueError("Amount must be a valid number.")

    if not amount.is_finite():
        raise ValueError("Amount must be finite.")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if amount > Decimal("99999999.99"):
        raise ValueError("Amount exceeds the allowed limit.")

    return amount.quantize(Decimal("0.01"))


def _normalize_text(value):
    if value is None:
        return None

    value = value.strip()
    return value or None


def create_payment(
    member_id,
    amount,
    payment_method,
    membership_id=None,
    personal_training_subscription_id=None,
    payment_status="completed",
    transaction_reference=None,
    notes=None,
):
    amount = _validate_amount(amount)

    payment_method = _normalize_text(payment_method)
    payment_status = _normalize_text(payment_status)

    if payment_method not in VALID_METHODS:
        raise ValueError("Invalid payment method.")

    if payment_status not in VALID_STATUSES:
        raise ValueError("Invalid payment status.")

    # Exactly one payment target is required.
    if (membership_id is None) == (
        personal_training_subscription_id is None
    ):
        raise ValueError(
            "Payment must target exactly one membership "
            "or PT subscription."
        )

    transaction_reference = _normalize_text(
        transaction_reference
    )
    notes = _normalize_text(notes)

    if transaction_reference and len(transaction_reference) > 150:
        raise ValueError("Transaction reference is too long.")

    if notes and len(notes) > 500:
        raise ValueError("Notes cannot exceed 500 characters.")

    with SessionLocal() as session:
        member = session.get(Member, member_id)

        if member is None:
            raise ValueError("Member not found.")

        if membership_id is not None:
            target = session.get(Membership, membership_id)

            if target is None:
                raise ValueError("Membership not found.")

        else:
            target = session.get(
                PersonalTrainingSubscription,
                personal_training_subscription_id,
            )

            if target is None:
                raise ValueError("PT subscription not found.")

        if target.member_id != member_id:
            raise ValueError(
                "Payment member does not match the linked service."
            )

        payment = Payment(
            member_id=member_id,
            membership_id=membership_id,
            personal_training_subscription_id=(
                personal_training_subscription_id
            ),
            amount=amount,
            payment_method=payment_method,
            payment_status=payment_status,
            transaction_reference=transaction_reference,
            notes=notes,
        )

        session.add(payment)
        session.commit()
        session.refresh(payment)

        return payment


def get_payment_by_id(payment_id):
    with SessionLocal() as session:
        return session.get(Payment, payment_id)


def get_all_payments(limit=100, offset=0):
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise ValueError("Offset cannot be negative.")

    with SessionLocal() as session:
        statement = (
            select(Payment)
            .order_by(Payment.id.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(session.scalars(statement).all())


def get_member_payments(member_id):
    with SessionLocal() as session:
        if session.get(Member, member_id) is None:
            raise ValueError("Member not found.")

        statement = (
            select(Payment)
            .where(Payment.member_id == member_id)
            .order_by(Payment.id.desc())
        )

        return list(session.scalars(statement).all())


def get_membership_payments(membership_id):
    with SessionLocal() as session:
        if session.get(Membership, membership_id) is None:
            raise ValueError("Membership not found.")

        statement = (
            select(Payment)
            .where(Payment.membership_id == membership_id)
            .order_by(Payment.id.desc())
        )

        return list(session.scalars(statement).all())


def update_payment_status(payment_id, payment_status):
    payment_status = _normalize_text(payment_status)

    if payment_status not in VALID_STATUSES:
        raise ValueError("Invalid payment status.")

    with SessionLocal() as session:
        payment = session.get(Payment, payment_id)

        if payment is None:
            raise ValueError("Payment not found.")

        payment.payment_status = payment_status

        session.commit()
        session.refresh(payment)

        return payment


def get_total_received():
    with SessionLocal() as session:
        statement = select(
            func.coalesce(
                func.sum(Payment.amount),
                Decimal("0.00"),
            )
        ).where(Payment.payment_status == "completed")

        return session.scalar(statement)
