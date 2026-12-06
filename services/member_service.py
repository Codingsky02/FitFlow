
from datetime import date
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from database.models import Member


# ============================================================
# VALIDATION HELPERS
# ============================================================

def _normalize_text(value):
    """Remove unnecessary spaces from text."""
    if isinstance(value, str):
        value = value.strip()
        return value or None

    return value


def _check_duplicate_member(
    session,
    phone,
    email=None,
    exclude_id=None
):
    """Check whether phone or email is already registered."""

    conditions = [Member.phone == phone]

    if email:
        conditions.append(Member.email == email)

    query = select(Member).where(or_(*conditions))

    if exclude_id is not None:
        query = query.where(Member.id != exclude_id)

    existing_member = session.scalar(query)

    if existing_member:
        if existing_member.phone == phone:
            raise ValueError("This phone number is already registered.")

        if email and existing_member.email == email:
            raise ValueError("This email is already registered.")


# ============================================================
# CREATE MEMBER
# ============================================================

def create_member(
    full_name,
    phone,
    email=None,
    gender=None,
    date_of_birth=None,
    address=None
):
    """Register a new gym member."""

    full_name = _normalize_text(full_name)
    phone = _normalize_text(phone)
    email = _normalize_text(email)
    gender = _normalize_text(gender)
    address = _normalize_text(address)

    if not full_name:
        raise ValueError("Member name is required.")

    if len(full_name) > 100:
        raise ValueError("Member name cannot exceed 100 characters.")

    if not phone:
        raise ValueError("Phone number is required.")

    if len(phone) > 20:
        raise ValueError("Phone number cannot exceed 20 characters.")

    if email and len(email) > 255:
        raise ValueError("Email cannot exceed 255 characters.")

    if gender and len(gender) > 20:
        raise ValueError("Gender cannot exceed 20 characters.")

    if address and len(address) > 500:
        raise ValueError("Address cannot exceed 500 characters.")

    if email:
        email = email.lower()

    if date_of_birth is not None:
        if not isinstance(date_of_birth, date):
            raise ValueError("Date of birth must be a datetime.date object.")

        if date_of_birth > date.today():
            raise ValueError("Date of birth cannot be in the future.")

    with SessionLocal() as session:
        try:
            _check_duplicate_member(
                session,
                phone,
                email
            )

            member = Member(
                full_name=full_name,
                phone=phone,
                email=email,
                gender=gender,
                date_of_birth=date_of_birth,
                address=address,
                is_active=True
            )

            session.add(member)
            session.commit()
            session.refresh(member)

            return member

        except IntegrityError:
            session.rollback()
            raise ValueError(
                "Could not create member. Phone or email may already exist."
            )


# ============================================================
# GET MEMBER BY ID
# ============================================================

def get_member_by_id(member_id):
    """Find a member using their database ID."""

    with SessionLocal() as session:
        return session.get(Member, member_id)


# ============================================================
# GET ALL MEMBERS
# ============================================================

def get_all_members(
    active_only=True,
    limit=100,
    offset=0
):
    """Return members with pagination."""

    if limit < 1 or offset < 0:
        raise ValueError("Invalid pagination values.")

    with SessionLocal() as session:
        query = select(Member)

        if active_only:
            query = query.where(Member.is_active.is_(True))

        query = (
            query
            .order_by(Member.id.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(session.scalars(query).all())


# ============================================================
# SEARCH MEMBERS
# ============================================================

def search_members(search_text, active_only=True):
    """Search members by name, phone or email."""

    search_text = _normalize_text(search_text)

    if not search_text:
        return []

    pattern = f"%{search_text}%"

    with SessionLocal() as session:
        query = select(Member).where(
            or_(
                Member.full_name.ilike(pattern),
                Member.phone.ilike(pattern),
                Member.email.ilike(pattern)
            )
        )

        if active_only:
            query = query.where(Member.is_active.is_(True))

        query = query.order_by(Member.id.desc())

        return list(session.scalars(query).all())


# ============================================================
# UPDATE MEMBER
# ============================================================

def update_member(member_id, **updates):
    """Update selected member details."""

    allowed_fields = {
        "full_name",
        "phone",
        "email",
        "gender",
        "date_of_birth",
        "address"
    }

    if not updates:
        raise ValueError("No update information provided.")

    invalid_fields = set(updates) - allowed_fields

    if invalid_fields:
        raise ValueError(
            f"Invalid fields: {', '.join(sorted(invalid_fields))}"
        )

    for field in ("full_name", "phone", "email", "gender", "address"):
        if field in updates:
            updates[field] = _normalize_text(updates[field])

    if "full_name" in updates:
        if not updates["full_name"]:
            raise ValueError("Member name cannot be empty.")

        if len(updates["full_name"]) > 100:
            raise ValueError("Member name cannot exceed 100 characters.")

    if "phone" in updates:
        if not updates["phone"]:
            raise ValueError("Phone number cannot be empty.")

        if len(updates["phone"]) > 20:
            raise ValueError("Phone number cannot exceed 20 characters.")

    if "email" in updates:
        if updates["email"]:
            updates["email"] = updates["email"].lower()

            if len(updates["email"]) > 255:
                raise ValueError("Email cannot exceed 255 characters.")

    if "gender" in updates and updates["gender"]:
        if len(updates["gender"]) > 20:
            raise ValueError("Gender cannot exceed 20 characters.")

    if "address" in updates and updates["address"]:
        if len(updates["address"]) > 500:
            raise ValueError("Address cannot exceed 500 characters.")

    if "date_of_birth" in updates:
        dob = updates["date_of_birth"]

        if dob is not None:
            if not isinstance(dob, date):
                raise ValueError("Date of birth must be a date object.")

            if dob > date.today():
                raise ValueError("Date of birth cannot be in the future.")

    with SessionLocal() as session:
        try:
            member = session.get(Member, member_id)

            if member is None:
                raise ValueError("Member not found.")

            if "phone" in updates or "email" in updates:
                _check_duplicate_member(
                    session,
                    updates.get("phone", member.phone),
                    updates.get("email", member.email),
                    exclude_id=member_id
                )

            for field, value in updates.items():
                setattr(member, field, value)

            session.commit()
            session.refresh(member)

            return member

        except IntegrityError:
            session.rollback()
            raise ValueError(
                "Could not update member. Phone or email may already exist."
            )


# ============================================================
# DEACTIVATE MEMBER
# ============================================================

def deactivate_member(member_id):
    """Deactivate a member without deleting their history."""

    with SessionLocal() as session:
        member = session.get(Member, member_id)

        if member is None:
            raise ValueError("Member not found.")

        if not member.is_active:
            return member

        member.is_active = False

        session.commit()
        session.refresh(member)

        return member
