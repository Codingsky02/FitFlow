from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from backend.api.routes.auth import (
    get_current_admin,
)
from backend.schemas.auth import AdminResponse

from backend.schemas.payment import (
    PaymentCreate,
    PaymentResponse,
    PaymentStatusUpdate,
)

from services.payment_service import (
    create_payment,
    get_payment_by_id,
    get_all_payments,
    get_member_payments,
    get_membership_payments,
    update_payment_status,
    get_total_received,
)

router = APIRouter(
    prefix="/payments",
    tags=["Payments"],
)


def handle_service_error(error: ValueError):
    message = str(error)

    if "not found" in message.lower():
        raise HTTPException(
            status_code=404,
            detail=message,
        )

    raise HTTPException(
        status_code=400,
        detail=message,
    )


@router.get(
    "/",
    response_model=list[PaymentResponse],
)
def list_payments(
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_all_payments(
            limit=limit,
            offset=offset,
        )
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/analytics/total-received",
)
def total_received(
    current_admin: AdminResponse = Depends(get_current_admin),
):
    total = get_total_received()

    return {
        "total_received": total or Decimal("0.00"),
        "currency": "INR",
    }


@router.get(
    "/member/{member_id}",
    response_model=list[PaymentResponse],
)
def member_payments(
    member_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_member_payments(member_id)
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/membership/{membership_id}",
    response_model=list[PaymentResponse],
)
def membership_payments(
    membership_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_membership_payments(membership_id)
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/{payment_id}",
    response_model=PaymentResponse,
)
def payment_details(
    payment_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    payment = get_payment_by_id(payment_id)

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found.",
        )

    return payment


@router.post(
    "/",
    response_model=PaymentResponse,
    status_code=201,
)
def add_payment(
    data: PaymentCreate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return create_payment(
            member_id=data.member_id,
            amount=data.amount,
            payment_method=data.payment_method,
            membership_id=data.membership_id,
            personal_training_subscription_id=(data.personal_training_subscription_id),
            payment_status=data.payment_status,
            transaction_reference=data.transaction_reference,
            notes=data.notes,
        )
    except ValueError as error:
        handle_service_error(error)


@router.patch(
    "/{payment_id}/status",
    response_model=PaymentResponse,
)
def change_payment_status(
    payment_id: int,
    data: PaymentStatusUpdate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return update_payment_status(
            payment_id,
            data.payment_status,
        )
    except ValueError as error:
        handle_service_error(error)
