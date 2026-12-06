
from decimal import Decimal, InvalidOperation

from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from database.models import Trainer


# ============================================================
# VALIDATION HELPERS
# ============================================================

def _normalize_text(value):
    """Remove unnecessary spaces from text."""
    if isinstance(value, str):
        value = value.strip()
        return value or None

    return value


def _validate_salary(salary):
    """Validate salary using Decimal."""

    if salary is None:
        return None

    if isinstance(salary, bool):
        raise ValueError("Salary must be a valid number.")

    try:
        salary = Decimal(str(salary))
    except (InvalidOperation, ValueError):
        raise ValueError("Salary must be a valid number.")

    if not salary.is_finite():
        raise ValueError("Salary must be a finite number.")

    if salary < 0:
        raise ValueError("Salary cannot be negative.")

    if salary > Decimal("99999999.99"):
        raise ValueError("Salary exceeds the maximum allowed amount.")

    return salary.quantize(Decimal("0.01"))


def _check_duplicate_trainer(
    session,
    phone,
    email=None,
    exclude_id=None
):
    """Check whether phone or email is already registered."""

    conditions = [Trainer.phone == phone]

    if email:
        conditions.append(Trainer.email == email)

    query = select(Trainer).where(or_(*conditions))

    if exclude_id is not None:
        query = query.where(Trainer.id != exclude_id)

    existing = session.scalar(query)

    if existing:
        if existing.phone == phone:
            raise ValueError("This phone number is already registered.")

        if email and existing.email == email:
            raise ValueError("This email is already registered.")


# ============================================================
# CREATE TRAINER
# ============================================================

def create_trainer(
    full_name,
    phone,
    email=None,
    specialization=None,
    salary=None
):
    """Register a new trainer."""

    full_name = _normalize_text(full_name)
    phone = _normalize_text(phone)
    email = _normalize_text(email)
    specialization = _normalize_text(specialization)
    salary = _validate_salary(salary)

    if not full_name:
        raise ValueError("Trainer name is required.")

    if len(full_name) > 100:
        raise ValueError("Trainer name cannot exceed 100 characters.")

    if not phone:
        raise ValueError("Phone number is required.")

    if len(phone) > 20:
        raise ValueError("Phone number cannot exceed 20 characters.")

    if email:
        email = email.lower()

        if len(email) > 255:
            raise ValueError("Email cannot exceed 255 characters.")

    if specialization and len(specialization) > 150:
        raise ValueError("Specialization cannot exceed 150 characters.")

    with SessionLocal() as session:
        try:
            _check_duplicate_trainer(session, phone, email)

            trainer = Trainer(
                full_name=full_name,
                phone=phone,
                email=email,
                specialization=specialization,
                salary=salary,
                is_active=True
            )

            session.add(trainer)
            session.commit()
            session.refresh(trainer)

            return trainer

        except IntegrityError:
            session.rollback()
            raise ValueError(
                "Could not create trainer. Phone or email may already exist."
            )


# ============================================================
# GET TRAINER BY ID
# ============================================================

def get_trainer_by_id(trainer_id):
    """Find a trainer using database ID."""

    with SessionLocal() as session:
        return session.get(Trainer, trainer_id)


# ============================================================
# GET ALL TRAINERS
# ============================================================

def get_all_trainers(
    active_only=True,
    limit=100,
    offset=0
):
    """Return trainers with pagination."""

    if (
        isinstance(limit, bool)
        or isinstance(offset, bool)
        or not isinstance(limit, int)
        or not isinstance(offset, int)
        or limit < 1
        or offset < 0
    ):
        raise ValueError("Invalid pagination values.")

    with SessionLocal() as session:
        query = select(Trainer)

        if active_only:
            query = query.where(Trainer.is_active.is_(True))

        query = (
            query
            .order_by(Trainer.id.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(session.scalars(query).all())


# ============================================================
# SEARCH TRAINERS
# ============================================================

def search_trainers(search_text, active_only=True):
    """Search trainers by name, phone, email or specialization."""

    search_text = _normalize_text(search_text)

    if not search_text:
        return []

    pattern = f"%{search_text}%"

    with SessionLocal() as session:
        query = select(Trainer).where(
            or_(
                Trainer.full_name.ilike(pattern),
                Trainer.phone.ilike(pattern),
                Trainer.email.ilike(pattern),
                Trainer.specialization.ilike(pattern)
            )
        )

        if active_only:
            query = query.where(Trainer.is_active.is_(True))

        query = query.order_by(Trainer.id.desc())

        return list(session.scalars(query).all())


# ============================================================
# UPDATE TRAINER
# ============================================================

def update_trainer(trainer_id, **updates):
    """Update selected trainer details."""

    allowed_fields = {
        "full_name",
        "phone",
        "email",
        "specialization",
        "salary"
    }

    if not updates:
        raise ValueError("No update information provided.")

    invalid_fields = set(updates) - allowed_fields

    if invalid_fields:
        raise ValueError(
            f"Invalid fields: {', '.join(sorted(invalid_fields))}"
        )

    for field in (
        "full_name",
        "phone",
        "email",
        "specialization"
    ):
        if field in updates:
            updates[field] = _normalize_text(updates[field])

    if "full_name" in updates:
        if not updates["full_name"]:
            raise ValueError("Trainer name cannot be empty.")

        if len(updates["full_name"]) > 100:
            raise ValueError("Trainer name cannot exceed 100 characters.")

    if "phone" in updates:
        if not updates["phone"]:
            raise ValueError("Phone number cannot be empty.")

        if len(updates["phone"]) > 20:
            raise ValueError("Phone number cannot exceed 20 characters.")

    if "email" in updates and updates["email"]:
        updates["email"] = updates["email"].lower()

        if len(updates["email"]) > 255:
            raise ValueError("Email cannot exceed 255 characters.")

    if "specialization" in updates and updates["specialization"]:
        if len(updates["specialization"]) > 150:
            raise ValueError(
                "Specialization cannot exceed 150 characters."
            )

    if "salary" in updates:
        updates["salary"] = _validate_salary(updates["salary"])

    with SessionLocal() as session:
        try:
            trainer = session.get(Trainer, trainer_id)

            if trainer is None:
                raise ValueError("Trainer not found.")

            if "phone" in updates or "email" in updates:
                _check_duplicate_trainer(
                    session,
                    updates.get("phone", trainer.phone),
                    updates.get("email", trainer.email),
                    exclude_id=trainer_id
                )

            for field, value in updates.items():
                setattr(trainer, field, value)

            session.commit()
            session.refresh(trainer)

            return trainer

        except IntegrityError:
            session.rollback()
            raise ValueError(
                "Could not update trainer. Phone or email may already exist."
            )


# ============================================================
# DEACTIVATE TRAINER
# ============================================================

def deactivate_trainer(trainer_id):
    """Deactivate trainer without deleting their history."""

    with SessionLocal() as session:
        trainer = session.get(Trainer, trainer_id)

        if trainer is None:
            raise ValueError("Trainer not found.")

        if not trainer.is_active:
            return trainer

        trainer.is_active = False

        session.commit()
        session.refresh(trainer)

        return trainer
