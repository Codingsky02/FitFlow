from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query

from backend.api.routes.auth import get_current_admin
from backend.schemas.auth import AdminResponse

from backend.schemas.attendance import (
    AttendanceCheckIn,
    AttendanceCheckOut,
    AttendanceResponse,
)

from services.attendance_service import (
    check_in_member,
    check_out_member,
    get_attendance_by_id,
    get_all_attendance,
    get_member_attendance,
    get_daily_attendance,
    get_open_attendance,
    get_daily_attendance_count,
)

router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"],
)


def handle_service_error(error: ValueError):
    message = str(error)

    if "not found" in message.lower():
        raise HTTPException(status_code=404, detail=message)

    raise HTTPException(status_code=400, detail=message)


@router.post(
    "/check-in",
    response_model=AttendanceResponse,
    status_code=201,
)
def check_in(
    data: AttendanceCheckIn,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return check_in_member(
            member_id=data.member_id,
            notes=data.notes,
            check_in_time=data.check_in_time,
        )
    except ValueError as error:
        handle_service_error(error)


@router.post(
    "/{attendance_id}/check-out",
    response_model=AttendanceResponse,
)
def check_out(
    attendance_id: int,
    data: AttendanceCheckOut,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return check_out_member(
            attendance_id=attendance_id,
            check_out_time=data.check_out_time,
        )
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/",
    response_model=list[AttendanceResponse],
)
def list_attendance(
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_all_attendance(limit=limit, offset=offset)
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/open",
    response_model=list[AttendanceResponse],
)
def list_open_attendance(
    current_admin: AdminResponse = Depends(get_current_admin),
):
    return get_open_attendance()


@router.get(
    "/member/{member_id}",
    response_model=list[AttendanceResponse],
)
def member_attendance(
    member_id: int,
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_member_attendance(
            member_id=member_id,
            limit=limit,
            offset=offset,
        )
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/daily/{attendance_date}/count",
)
def daily_attendance_count(
    attendance_date: date,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        count = get_daily_attendance_count(attendance_date)

        return {
            "date": attendance_date,
            "count": count,
        }
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/daily/{attendance_date}",
    response_model=list[AttendanceResponse],
)
def daily_attendance(
    attendance_date: date,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        return get_daily_attendance(attendance_date)
    except ValueError as error:
        handle_service_error(error)


@router.get(
    "/{attendance_id}",
    response_model=AttendanceResponse,
)
def attendance_details(
    attendance_id: int,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    try:
        attendance = get_attendance_by_id(attendance_id)
    except ValueError as error:
        handle_service_error(error)

    if attendance is None:
        raise HTTPException(
            status_code=404,
            detail="Attendance record not found.",
        )

    return attendance
