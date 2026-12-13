
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Boolean,
    Date,
    DateTime,
    Numeric,
    ForeignKey,
    CheckConstraint,
    func,
)

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# ============================================================
# BASE
# ============================================================

class Base(DeclarativeBase):
    pass


# ============================================================
# ADMIN
# ============================================================

class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# ============================================================
# MEMBER
# ============================================================

class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str | None] = mapped_column(
        String(255),
        unique=True,
        nullable=True
    )

    phone: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False
    )

    gender: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    date_of_birth: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    address: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# ============================================================
# TRAINER
# ============================================================

class Trainer(Base):
    __tablename__ = "trainers"

    __table_args__ = (
        CheckConstraint(
            "salary IS NULL OR salary >= 0",
            name="ck_trainer_salary"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str | None] = mapped_column(
        String(255),
        unique=True,
        nullable=True
    )

    phone: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False
    )

    specialization: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    salary: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True
    )

    joining_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )


# ============================================================
# MEMBERSHIP PLAN
# ============================================================

class MembershipPlan(Base):
    __tablename__ = "membership_plans"

    __table_args__ = (
        CheckConstraint(
            "duration_days > 0",
            name="ck_plan_duration"
        ),
        CheckConstraint(
            "price >= 0",
            name="ck_plan_price"
        ),
        CheckConstraint(
            "discount_percentage >= 0 AND discount_percentage <= 100",
            name="ck_plan_discount"
        ),
        CheckConstraint(
            "plan_type IN ('standard', 'custom')",
            name="ck_plan_type"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    plan_type: Mapped[str] = mapped_column(
        String(30),
        default="standard",
        nullable=False
    )
    # standard, custom

    duration_days: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    discount_percentage: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# ============================================================
# MEMBERSHIP
# ============================================================

class Membership(Base):
    __tablename__ = "memberships"

    __table_args__ = (
        CheckConstraint(
            "end_date >= start_date",
            name="ck_membership_dates"
        ),
        CheckConstraint(
            "original_price >= 0",
            name="ck_membership_original"
        ),
        CheckConstraint(
            "discount_amount >= 0",
            name="ck_membership_discount"
        ),
        CheckConstraint(
            "discount_amount <= original_price",
            name="ck_membership_discount_limit"
        ),
        CheckConstraint(
            "final_price >= 0",
            name="ck_membership_final"
        ),
        CheckConstraint(
            "status IN ('pending', 'active', 'expired', 'frozen', 'cancelled')",
            name="ck_membership_status"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    member_id: Mapped[int] = mapped_column(
        ForeignKey("members.id"),
        nullable=False
    )

    plan_id: Mapped[int] = mapped_column(
        ForeignKey("membership_plans.id"),
        nullable=False
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    original_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    final_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False
    )
    # pending, active, expired, frozen, cancelled

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# ============================================================
# PAYMENT
# ============================================================

class Payment(Base):
    __tablename__ = "payments"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="ck_payment_amount"
        ),
        CheckConstraint(
            """
            (membership_id IS NOT NULL AND personal_training_subscription_id IS NULL)
            OR
            (membership_id IS NULL AND personal_training_subscription_id IS NOT NULL)
            """,
            name="ck_payment_exactly_one_target"
        ),
        CheckConstraint(
            "payment_method IN ('cash', 'upi', 'card', 'bank_transfer', 'online')",
            name="ck_payment_method"
        ),
        CheckConstraint(
            "payment_status IN ('pending', 'completed', 'failed', 'refunded')",
            name="ck_payment_status"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    member_id: Mapped[int] = mapped_column(
        ForeignKey("members.id"),
        nullable=False
    )

    membership_id: Mapped[int | None] = mapped_column(
        ForeignKey("memberships.id"),
        nullable=True
    )

    personal_training_subscription_id: Mapped[int | None] = mapped_column(
        ForeignKey("personal_training_subscriptions.id"),
        nullable=True
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    payment_method: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )
    # cash, upi, card, bank_transfer, online

    payment_status: Mapped[str] = mapped_column(
        String(20),
        default="completed",
        nullable=False
    )
    # pending, completed, failed, refunded

    transaction_reference: Mapped[str | None] = mapped_column(
        String(150),
        unique=True,
        nullable=True
    )

    payment_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    notes: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )


# ============================================================
# ATTENDANCE
# ============================================================

class Attendance(Base):
    __tablename__ = "attendance"

    __table_args__ = (
        CheckConstraint(
            "check_out IS NULL OR check_out >= check_in",
            name="ck_attendance_checkout"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    member_id: Mapped[int] = mapped_column(
        ForeignKey("members.id"),
        nullable=False
    )

    check_in: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    check_out: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    notes: Mapped[str | None] = mapped_column(
        String(300),
        nullable=True
    )


# ============================================================
# EXPENSE
# ============================================================

class Expense(Base):
    __tablename__ = "expenses"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="ck_expense_amount"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    title: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    expense_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    payment_method: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    notes: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# ============================================================
# PERSONAL TRAINING PACKAGE
# ============================================================

class PersonalTrainingPackage(Base):
    __tablename__ = "personal_training_packages"

    __table_args__ = (
        CheckConstraint(
            "total_sessions > 0",
            name="ck_pt_package_sessions"
        ),
        CheckConstraint(
            "price >= 0",
            name="ck_pt_package_price"
        ),
        CheckConstraint(
            "validity_days > 0",
            name="ck_pt_package_validity"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    total_sessions: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    validity_days: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# ============================================================
# PERSONAL TRAINING SUBSCRIPTION
# ============================================================

class PersonalTrainingSubscription(Base):
    __tablename__ = "personal_training_subscriptions"

    __table_args__ = (
        CheckConstraint(
            "total_sessions > 0",
            name="ck_pt_subscription_sessions"
        ),
        CheckConstraint(
            "purchase_price >= 0",
            name="ck_pt_subscription_price"
        ),
        CheckConstraint(
            "expiry_date >= start_date",
            name="ck_pt_subscription_dates"
        ),
        CheckConstraint(
            "status IN ('active', 'completed', 'expired', 'cancelled')",
            name="ck_pt_subscription_status"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    member_id: Mapped[int] = mapped_column(
        ForeignKey("members.id"),
        nullable=False
    )

    trainer_id: Mapped[int] = mapped_column(
        ForeignKey("trainers.id"),
        nullable=False
    )

    package_id: Mapped[int] = mapped_column(
        ForeignKey("personal_training_packages.id"),
        nullable=False
    )

    total_sessions: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    purchase_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    expiry_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        nullable=False
    )
    # active, completed, expired, cancelled

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# ============================================================
# PERSONAL TRAINING SESSION
# ============================================================

class PersonalTrainingSession(Base):
    __tablename__ = "personal_training_sessions"

    __table_args__ = (
        CheckConstraint(
            "duration_minutes > 0",
            name="ck_pt_session_duration"
        ),
        CheckConstraint(
            "status IN ('scheduled', 'completed', 'cancelled', 'missed')",
            name="ck_pt_session_status"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    subscription_id: Mapped[int] = mapped_column(
        ForeignKey("personal_training_subscriptions.id"),
        nullable=False
    )

    trainer_id: Mapped[int] = mapped_column(
        ForeignKey("trainers.id"),
        nullable=False
    )

    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    duration_minutes: Mapped[int] = mapped_column(
        Integer,
        default=60,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="scheduled",
        nullable=False
    )
    # scheduled, completed, cancelled, missed

    notes: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )



# ============================================================
# GYM SETTINGS
# ============================================================

class GymSettings(Base):
    __tablename__ = "gym_settings"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    gym_name: Mapped[str] = mapped_column(
        String(150),
        default="FitFlow Gym",
        nullable=False
    )

    owner_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    address: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    currency: Mapped[str] = mapped_column(
        String(10),
        default="INR",
        nullable=False
    )

    timezone: Mapped[str] = mapped_column(
        String(50),
        default="Asia/Kolkata",
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
