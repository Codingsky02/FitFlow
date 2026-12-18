from fastapi import APIRouter, Depends, HTTPException
from database.connection import test_connection
from backend.api.routes.auth import get_current_admin
from backend.schemas.auth import AdminResponse

from backend.schemas.settings import (
    GymSettingsUpdate,
    GymSettingsResponse,
)

from services.settings_service import (
    get_gym_settings,
    save_gym_settings,
)

router = APIRouter(
    prefix="/settings",
    tags=["Settings"],
)

@router.get("/database/test")
def test_database_connection(
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        test_connection()
        return {
            "status": "connected",
            "message": "Database connection successful.",
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to the database.",
        )

def handle_service_error(error: ValueError):
    raise HTTPException(
        status_code=400,
        detail=str(error),
    )


@router.get(
    "/",
    response_model=GymSettingsResponse,
)
def get_settings_endpoint(
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_gym_settings()

    except ValueError as error:
        handle_service_error(error)


@router.patch(
    "/",
    response_model=GymSettingsResponse,
)
def update_settings_endpoint(
    data: GymSettingsUpdate,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="At least one field must be provided.",
        )

    try:
        # Fetch existing settings.
        current = get_gym_settings()

        # Merge only provided fields.
        current.update(updates)

        # Save through existing service.
        return save_gym_settings(
            gym_name=current["gym_name"],
            owner_name=current["owner_name"],
            phone=current["phone"],
            email=current["email"],
            address=current["address"],
            currency=current["currency"],
            timezone=current["timezone"],
        )

    except ValueError as error:
        handle_service_error(error)
