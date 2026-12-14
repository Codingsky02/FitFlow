from fastapi import APIRouter, Depends, HTTPException, Query

from backend.api.routes.auth import get_current_admin
from backend.schemas.personal_training import (
    PTPackageCreate,
    PTPackageUpdate,
    PTPackageResponse,
    PTSubscriptionCreate,
    PTSubscriptionStatusUpdate,
    PTSubscriptionResponse,
    PTSessionCreate,
    PTSessionStatusUpdate,
    PTSessionResponse,
    PTSessionAnalyticsResponse,
)
from services.personal_training_service import (
    create_pt_package,
    get_pt_package_by_id,
    get_all_pt_packages,
    search_pt_packages,
    update_pt_package,
    deactivate_pt_package,
    create_pt_subscription,
    get_pt_subscription_by_id,
    get_all_pt_subscriptions,
    get_member_pt_subscriptions,
    update_pt_subscription_status,
    schedule_pt_session,
    get_pt_session_by_id,
    get_all_pt_sessions,
    get_subscription_pt_sessions,
    update_pt_session_status,
    get_remaining_pt_sessions,
    get_completed_pt_session_count,
)

router = APIRouter(
    prefix="/pt",
    tags=["Personal Training"],
)


# ============================================================
# ERROR HANDLER
# ============================================================


def handle_service_error(error):
    message = str(error)

    if "not found" in message.lower():
        raise HTTPException(status_code=404, detail=message)

    raise HTTPException(status_code=400, detail=message)


# ============================================================
# PACKAGE ENDPOINTS
# ============================================================


@router.post(
    "/packages/",
    response_model=PTPackageResponse,
    status_code=201,
)
def create_package(
    data: PTPackageCreate,
    current_admin=Depends(get_current_admin),
):
    try:
        return create_pt_package(
            name=data.name,
            description=data.description,
            total_sessions=data.total_sessions,
            price=data.price,
            validity_days=data.validity_days,
        )
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/packages/",
    response_model=list[PTPackageResponse],
)
def list_packages(
    active_only: bool = Query(default=True),
    current_admin=Depends(get_current_admin),
):
    return get_all_pt_packages(active_only=active_only)


@router.get(
    "/packages/search",
    response_model=list[PTPackageResponse],
)
def search_packages(
    query: str = Query(min_length=1, max_length=100),
    active_only: bool = Query(default=True),
    current_admin=Depends(get_current_admin),
):
    try:
        return search_pt_packages(
            query=query,
            active_only=active_only,
        )
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/packages/{package_id}",
    response_model=PTPackageResponse,
)
def get_package(
    package_id: int,
    current_admin=Depends(get_current_admin),
):
    try:
        package = get_pt_package_by_id(package_id)

        if package is None:
            raise HTTPException(
                status_code=404,
                detail="PT package not found.",
            )

        return package

    except ValueError as error:
        handle_service_error(error)


@router.patch(
    "/packages/{package_id}",
    response_model=PTPackageResponse,
)
def update_package(
    package_id: int,
    data: PTPackageUpdate,
    current_admin=Depends(get_current_admin),
):
    try:
        updates = data.model_dump(exclude_unset=True)

        if not updates:
            raise HTTPException(
                status_code=400,
                detail="At least one field must be provided.",
            )

        return update_pt_package(
            package_id=package_id,
            **updates,
        )

    except ValueError as error:
        handle_service_error(error)


@router.post(
    "/packages/{package_id}/deactivate",
    response_model=PTPackageResponse,
)
def deactivate_package(
    package_id: int,
    current_admin=Depends(get_current_admin),
):
    try:
        return deactivate_pt_package(package_id)

    except ValueError as error:
        handle_service_error(error)


# ============================================================
# SUBSCRIPTION ENDPOINTS
# ============================================================


@router.post(
    "/subscriptions/",
    response_model=PTSubscriptionResponse,
    status_code=201,
)
def create_subscription(
    data: PTSubscriptionCreate,
    current_admin=Depends(get_current_admin),
):
    try:
        return create_pt_subscription(
            member_id=data.member_id,
            trainer_id=data.trainer_id,
            package_id=data.package_id,
            start_date=data.start_date,
        )

    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/subscriptions/",
    response_model=list[PTSubscriptionResponse],
)
def list_subscriptions(
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_admin=Depends(get_current_admin),
):
    try:
        return get_all_pt_subscriptions(
            limit=limit,
            offset=offset,
        )

    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/subscriptions/member/{member_id}",
    response_model=list[PTSubscriptionResponse],
)
def list_member_subscriptions(
    member_id: int,
    current_admin=Depends(get_current_admin),
):
    try:
        return get_member_pt_subscriptions(member_id)

    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/subscriptions/{subscription_id}/analytics",
    response_model=PTSessionAnalyticsResponse,
)
def subscription_analytics(
    subscription_id: int,
    current_admin=Depends(get_current_admin),
):
    try:
        subscription = get_pt_subscription_by_id(subscription_id)

        if subscription is None:
            raise HTTPException(
                status_code=404,
                detail="PT subscription not found.",
            )

        completed = get_completed_pt_session_count(subscription_id)
        remaining = get_remaining_pt_sessions(subscription_id)

        return {
            "subscription_id": subscription_id,
            "total_sessions": subscription.total_sessions,
            "completed_sessions": completed,
            "remaining_sessions": remaining,
        }

    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/subscriptions/{subscription_id}",
    response_model=PTSubscriptionResponse,
)
def get_subscription(
    subscription_id: int,
    current_admin=Depends(get_current_admin),
):
    try:
        subscription = get_pt_subscription_by_id(subscription_id)

        if subscription is None:
            raise HTTPException(
                status_code=404,
                detail="PT subscription not found.",
            )

        return subscription

    except ValueError as error:
        handle_service_error(error)


@router.patch(
    "/subscriptions/{subscription_id}/status",
    response_model=PTSubscriptionResponse,
)
def update_subscription_status(
    subscription_id: int,
    data: PTSubscriptionStatusUpdate,
    current_admin=Depends(get_current_admin),
):
    try:
        return update_pt_subscription_status(
            subscription_id=subscription_id,
            status=data.status,
        )

    except ValueError as error:
        handle_service_error(error)


# ============================================================
# SESSION ENDPOINTS
# ============================================================


@router.post(
    "/sessions/",
    response_model=PTSessionResponse,
    status_code=201,
)
def create_session(
    data: PTSessionCreate,
    current_admin=Depends(get_current_admin),
):
    try:
        return schedule_pt_session(
            subscription_id=data.subscription_id,
            scheduled_at=data.scheduled_at,
            duration_minutes=data.duration_minutes,
            notes=data.notes,
        )

    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/sessions/",
    response_model=list[PTSessionResponse],
)
def list_sessions(
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_admin=Depends(get_current_admin),
):
    try:
        return get_all_pt_sessions(
            limit=limit,
            offset=offset,
        )

    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/sessions/subscription/{subscription_id}",
    response_model=list[PTSessionResponse],
)
def list_subscription_sessions(
    subscription_id: int,
    current_admin=Depends(get_current_admin),
):
    try:
        return get_subscription_pt_sessions(subscription_id)

    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/sessions/{session_id}",
    response_model=PTSessionResponse,
)
def get_session(
    session_id: int,
    current_admin=Depends(get_current_admin),
):
    try:
        training_session = get_pt_session_by_id(session_id)

        if training_session is None:
            raise HTTPException(
                status_code=404,
                detail="PT session not found.",
            )

        return training_session

    except ValueError as error:
        handle_service_error(error)


@router.patch(
    "/sessions/{session_id}/status",
    response_model=PTSessionResponse,
)
def update_session_status(
    session_id: int,
    data: PTSessionStatusUpdate,
    current_admin=Depends(get_current_admin),
):
    try:
        return update_pt_session_status(
            session_id=session_id,
            status=data.status,
            notes=data.notes,
        )

    except ValueError as error:
        handle_service_error(error)
