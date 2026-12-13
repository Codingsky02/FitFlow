import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from database.models import GymSettings

# ============================================================
# VALIDATION HELPERS
# ============================================================


def _clean_text(value, field_name, max_length, required=False):
    if value is None:
        value = ""

    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")

    value = value.strip()

    if required and not value:
        raise ValueError(f"{field_name} is required.")

    if len(value) > max_length:
        raise ValueError(f"{field_name} cannot exceed {max_length} characters.")

    return value or None


def _validate_email(email):
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Please enter a valid email address.")

    return email


def _validate_timezone(timezone):
    try:
        ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError("Please enter a valid timezone.")

    return timezone


# ============================================================
# SETTINGS SERIALIZATION
# ============================================================


def _settings_to_dict(settings):
    return {
        "id": settings.id,
        "gym_name": settings.gym_name,
        "owner_name": settings.owner_name or "",
        "phone": settings.phone or "",
        "email": settings.email or "",
        "address": settings.address or "",
        "currency": settings.currency,
        "timezone": settings.timezone,
    }


# ============================================================
# GET OR CREATE DEFAULT SETTINGS
# ============================================================


def _get_or_create_settings(session):
    settings = session.get(GymSettings, 1)

    if settings:
        return settings

    settings = GymSettings(
        id=1,
        gym_name="FitFlow Gym",
        currency="INR",
        timezone="Asia/Kolkata",
    )

    session.add(settings)

    try:
        session.commit()
    except IntegrityError:
        session.rollback()

        settings = session.get(GymSettings, 1)

        if settings is None:
            raise

    return settings


# ============================================================
# GET SETTINGS
# ============================================================


def get_gym_settings():
    with SessionLocal() as session:
        settings = _get_or_create_settings(session)
        return _settings_to_dict(settings)


# ============================================================
# SAVE SETTINGS
# ============================================================


def save_gym_settings(
    gym_name,
    owner_name="",
    phone="",
    email="",
    address="",
    currency="INR",
    timezone="Asia/Kolkata",
):
    gym_name = _clean_text(gym_name, "Gym name", 150, required=True)

    owner_name = _clean_text(owner_name, "Owner name", 100)
    phone = _clean_text(phone, "Phone number", 20)
    email = _clean_text(email, "Email address", 255)
    address = _clean_text(address, "Gym address", 500)

    currency = _clean_text(currency or "INR", "Currency", 10, required=True).upper()

    timezone = _clean_text(timezone or "Asia/Kolkata", "Timezone", 50, required=True)

    email = _validate_email(email)
    timezone = _validate_timezone(timezone)

    with SessionLocal() as session:
        settings = _get_or_create_settings(session)

        settings.gym_name = gym_name
        settings.owner_name = owner_name
        settings.phone = phone
        settings.email = email
        settings.address = address
        settings.currency = currency
        settings.timezone = timezone

        session.commit()
        session.refresh(settings)

        return _settings_to_dict(settings)
