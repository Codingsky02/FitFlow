from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from backend.api.routes.auth import get_current_admin
from backend.schemas.auth import AdminResponse
from backend.schemas.membership import (
    MembershipCreate,
    MembershipResponse,
    MembershipStatusUpdate,
)

from services.membership_service import (
    create_membership,
    get_membership_by_id,
    get_all_memberships,
    get_member_memberships,
    update_membership_status,
)

router = APIRouter(
    prefix="/memberships",
    tags=["Memberships"],
)


VALID_STATUSES = {
    "pending",
    "active",
    "expired",
    "frozen",
    "cancelled",
}


@router.get("/", response_model=list[MembershipResponse])
def list_memberships(
    status: (
        Literal["pending", "active", "expired", "frozen", "cancelled"] | None
    ) = None,
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_all_memberships(
            status=status,
            limit=limit,
            offset=offset,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get(
    "/member/{member_id}",
    response_model=list[MembershipResponse],
)
def list_member_memberships(
    member_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_member_memberships(member_id)
    except ValueError as exc:
        status_code = 404 if str(exc) == "Member not found." else 400
        raise HTTPException(status_code=status_code, detail=str(exc))


@router.get("/{membership_id}", response_model=MembershipResponse)
def get_membership(
    membership_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    membership = get_membership_by_id(membership_id)

    if membership is None:
        raise HTTPException(
            status_code=404,
            detail="Membership not found.",
        )

    return membership


@router.post(
    "/",
    response_model=MembershipResponse,
    status_code=201,
)
def add_membership(
    data: MembershipCreate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return create_membership(**data.model_dump())
    except ValueError as exc:
        message = str(exc)

        if message in {
            "Member not found.",
            "Membership plan not found.",
        }:
            status_code = 404
        else:
            status_code = 400

        raise HTTPException(
            status_code=status_code,
            detail=message,
        )


@router.patch(
    "/{membership_id}/status",
    response_model=MembershipResponse,
)
def edit_membership_status(
    membership_id: int,
    data: MembershipStatusUpdate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return update_membership_status(
            membership_id,
            data.status,
        )
    except ValueError as exc:
        message = str(exc)

        status_code = 404 if message == "Membership not found." else 400

        raise HTTPException(
            status_code=status_code,
            detail=message,
        )


@router.post(
    "/{membership_id}/freeze",
    response_model=MembershipResponse,
)
def freeze_membership(
    membership_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return update_membership_status(
            membership_id,
            "frozen",
        )
    except ValueError as exc:
        status_code = 404 if str(exc) == "Membership not found." else 400
        raise HTTPException(status_code=status_code, detail=str(exc))


@router.post(
    "/{membership_id}/unfreeze",
    response_model=MembershipResponse,
)
def unfreeze_membership(
    membership_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return update_membership_status(
            membership_id,
            "active",
        )
    except ValueError as exc:
        status_code = 404 if str(exc) == "Membership not found." else 400
        raise HTTPException(status_code=status_code, detail=str(exc))
