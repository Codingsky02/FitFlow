from fastapi import APIRouter, Depends, HTTPException, Query

from backend.api.routes.auth import get_current_admin
from backend.schemas.auth import AdminResponse
from backend.schemas.plan import PlanCreate, PlanUpdate, PlanResponse

from services.plan_service import (
    create_plan,
    get_plan_by_id,
    get_all_plans,
    search_plans,
    update_plan,
    deactivate_plan,
)

router = APIRouter(
    prefix="/plans",
    tags=["Membership Plans"],
)


@router.get("/", response_model=list[PlanResponse])
def list_plans(
    active_only: bool = True,
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_all_plans(
            active_only=active_only,
            limit=limit,
            offset=offset,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/search", response_model=list[PlanResponse])
def find_plans(
    q: str = Query(min_length=1, max_length=255),
    active_only: bool = True,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    return search_plans(
        search_text=q,
        active_only=active_only,
    )


@router.get("/{plan_id}", response_model=PlanResponse)
def get_plan(
    plan_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    plan = get_plan_by_id(plan_id)

    if plan is None:
        raise HTTPException(
            status_code=404,
            detail="Membership plan not found.",
        )

    return plan


@router.post(
    "/",
    response_model=PlanResponse,
    status_code=201,
)
def add_plan(
    data: PlanCreate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return create_plan(**data.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.patch("/{plan_id}", response_model=PlanResponse)
def edit_plan(
    plan_id: int,
    data: PlanUpdate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update information provided.",
        )

    try:
        return update_plan(plan_id, **updates)
    except ValueError as exc:
        status_code = 404 if str(exc) == "Plan not found." else 400
        raise HTTPException(status_code=status_code, detail=str(exc))


@router.post(
    "/{plan_id}/deactivate",
    response_model=PlanResponse,
)
def disable_plan(
    plan_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return deactivate_plan(plan_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
