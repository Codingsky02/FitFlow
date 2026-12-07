
from datetime import datetime, date, time, timedelta, timezone

from sqlalchemy import select, func

from database.connection import SessionLocal
from database.models import Attendance, Member


# ============================================================
# VALIDATION
# ============================================================

def _validate_id(value, field_name="ID"):
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{field_name} must be a positive integer.")


def _normalize_notes(notes):
    if notes is None:
        return None

    if not isinstance(notes, str):
        raise ValueError("Notes must be text.")

    notes = notes.strip()

    if not notes:
        return None

    if len(notes) > 300:
        raise ValueError("Notes cannot exceed 300 characters.")

    return notes


def _validate_datetime(value, field_name):
    if not isinstance(value, datetime):
        raise ValueError(f"{field_name} must be a datetime object.")

    return value


# ============================================================
# CHECK IN MEMBER
# ============================================================

def check_in_member(member_id, notes=None, check_in_time=None):
    _validate_id(member_id, "Member ID")
    notes = _normalize_notes(notes)

    if check_in_time is not None:
        check_in_time = _validate_datetime(
            check_in_time, "Check-in time"
        )

    with SessionLocal() as session:
        member = session.get(Member, member_id)

        if member is None:
            raise ValueError("Member not found.")

        if not member.is_active:
            raise ValueError("Inactive members cannot check in.")

        open_attendance = session.scalar(
            select(Attendance).where(
                Attendance.member_id == member_id,
                Attendance.check_out.is_(None)
            )
        )

        if open_attendance is not None:
            raise ValueError("Member already has an open check-in.")

        attendance_data = {
            "member_id": member_id,
            "notes": notes,
        }

        if check_in_time is not None:
            attendance_data["check_in"] = check_in_time

        attendance = Attendance(**attendance_data)

        session.add(attendance)
        session.commit()
        session.refresh(attendance)

        return attendance


# ============================================================
# CHECK OUT MEMBER
# ============================================================

def check_out_member(attendance_id, check_out_time=None):
    _validate_id(attendance_id, "Attendance ID")

    if check_out_time is not None:
        check_out_time = _validate_datetime(
            check_out_time, "Check-out time"
        )

    with SessionLocal() as session:
        attendance = session.get(Attendance, attendance_id)

        if attendance is None:
            raise ValueError("Attendance record not found.")

        if attendance.check_out is not None:
            raise ValueError("Member has already checked out.")

        checkout_time = check_out_time or datetime.now(timezone.utc)

        checkin_time = attendance.check_in

        # Handle database timestamps that may be timezone-naive.
        if checkin_time.tzinfo is None and checkout_time.tzinfo is not None:
            checkout_time = checkout_time.replace(tzinfo=None)

        if checkin_time.tzinfo is not None and checkout_time.tzinfo is None:
            checkout_time = checkout_time.replace(tzinfo=timezone.utc)

        if checkout_time < checkin_time:
            raise ValueError("Check-out cannot be before check-in.")

        attendance.check_out = checkout_time

        session.commit()
        session.refresh(attendance)

        return attendance


# ============================================================
# GET ATTENDANCE BY ID
# ============================================================

def get_attendance_by_id(attendance_id):
    _validate_id(attendance_id, "Attendance ID")

    with SessionLocal() as session:
        return session.get(Attendance, attendance_id)


# ============================================================
# GET ALL ATTENDANCE
# ============================================================

def get_all_attendance(limit=100, offset=0):
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise ValueError("Offset must be a non-negative integer.")

    with SessionLocal() as session:
        statement = (
            select(Attendance)
            .order_by(Attendance.id.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(session.scalars(statement).all())


# ============================================================
# GET MEMBER ATTENDANCE HISTORY
# ============================================================

def get_member_attendance(member_id, limit=100, offset=0):
    _validate_id(member_id, "Member ID")

    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise ValueError("Offset must be a non-negative integer.")

    with SessionLocal() as session:
        statement = (
            select(Attendance)
            .where(Attendance.member_id == member_id)
            .order_by(Attendance.check_in.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(session.scalars(statement).all())


# ============================================================
# GET ATTENDANCE FOR A DATE
# ============================================================

def get_daily_attendance(attendance_date):
    if not isinstance(attendance_date, date) or isinstance(attendance_date, datetime):
        raise ValueError("Attendance date must be a date object.")

    start_time = datetime.combine(attendance_date, time.min)
    end_time = start_time + timedelta(days=1)

    with SessionLocal() as session:
        statement = (
            select(Attendance)
            .where(
                Attendance.check_in >= start_time,
                Attendance.check_in < end_time
            )
            .order_by(Attendance.check_in.asc())
        )

        return list(session.scalars(statement).all())


# ============================================================
# GET OPEN ATTENDANCE
# ============================================================

def get_open_attendance():
    with SessionLocal() as session:
        statement = (
            select(Attendance)
            .where(Attendance.check_out.is_(None))
            .order_by(Attendance.check_in.asc())
        )

        return list(session.scalars(statement).all())


# ============================================================
# DAILY ATTENDANCE COUNT
# ============================================================

def get_daily_attendance_count(attendance_date):
    if not isinstance(attendance_date, date) or isinstance(attendance_date, datetime):
        raise ValueError("Attendance date must be a date object.")

    start_time = datetime.combine(attendance_date, time.min)
    end_time = start_time + timedelta(days=1)

    with SessionLocal() as session:
        statement = (
            select(func.count(Attendance.id))
            .where(
                Attendance.check_in >= start_time,
                Attendance.check_in < end_time
            )
        )

        return session.scalar(statement) or 0
    