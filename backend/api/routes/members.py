from fastapi import APIRouter, Depends, HTTPException, Query

from backend.api.routes.auth import get_current_admin
from backend.schemas.auth import AdminResponse
from backend.schemas.member import (
    MemberCreate,
    MemberUpdate,
    MemberResponse,
)

from services.member_service import (
    create_member,
    get_member_by_id,
    get_all_members,
    search_members,
    update_member,
    deactivate_member,
)

router = APIRouter(prefix="/members", tags=["Members"])


@router.get("/", response_model=list[MemberResponse])
def list_members(
    active_only: bool = True,
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_all_members(
            active_only=active_only,
            limit=limit,
            offset=offset,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/search", response_model=list[MemberResponse])
def find_members(
    q: str = Query(min_length=1, max_length=255),
    active_only: bool = True,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    return search_members(q, active_only=active_only)


@router.get("/{member_id}", response_model=MemberResponse)
def get_member(
    member_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    member = get_member_by_id(member_id)

    if member is None:
        raise HTTPException(
            status_code=404,
            detail="Member not found.",
        )

    return member


@router.post("/", response_model=MemberResponse, status_code=201)
def add_member(
    data: MemberCreate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return create_member(**data.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.patch("/{member_id}", response_model=MemberResponse)
def edit_member(
    member_id: int,
    data: MemberUpdate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update information provided.",
        )

    try:
        return update_member(member_id, **updates)
    except ValueError as exc:
        status_code = 404 if str(exc) == "Member not found." else 400
        raise HTTPException(status_code=status_code, detail=str(exc))


@router.post("/{member_id}/deactivate", response_model=MemberResponse)
def disable_member(
    member_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return deactivate_member(member_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
