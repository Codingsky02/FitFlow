from fastapi import APIRouter, Depends, HTTPException, Query

from backend.api.routes.auth import get_current_admin
from backend.schemas.auth import AdminResponse
from backend.schemas.trainer import (
    TrainerCreate,
    TrainerUpdate,
    TrainerResponse,
)

from services.trainer_service import (
    create_trainer,
    get_trainer_by_id,
    get_all_trainers,
    search_trainers,
    update_trainer,
    deactivate_trainer,
)

router = APIRouter(prefix="/trainers", tags=["Trainers"])


@router.get("/", response_model=list[TrainerResponse])
def list_trainers(
    active_only: bool = True,
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_all_trainers(
            active_only=active_only,
            limit=limit,
            offset=offset,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/search", response_model=list[TrainerResponse])
def find_trainers(
    q: str = Query(min_length=1, max_length=255),
    active_only: bool = True,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    return search_trainers(q, active_only=active_only)


@router.get("/{trainer_id}", response_model=TrainerResponse)
def get_trainer(
    trainer_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    trainer = get_trainer_by_id(trainer_id)

    if trainer is None:
        raise HTTPException(
            status_code=404,
            detail="Trainer not found.",
        )

    return trainer


@router.post("/", response_model=TrainerResponse, status_code=201)
def add_trainer(
    data: TrainerCreate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return create_trainer(**data.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.patch("/{trainer_id}", response_model=TrainerResponse)
def edit_trainer(
    trainer_id: int,
    data: TrainerUpdate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update information provided.",
        )

    try:
        return update_trainer(trainer_id, **updates)
    except ValueError as exc:
        status_code = 404 if str(exc) == "Trainer not found." else 400
        raise HTTPException(status_code=status_code, detail=str(exc))


@router.post(
    "/{trainer_id}/deactivate",
    response_model=TrainerResponse,
)
def disable_trainer(
    trainer_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return deactivate_trainer(trainer_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
