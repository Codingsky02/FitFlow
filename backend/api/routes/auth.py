import jwt

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)
from sqlalchemy import or_, select
from sqlalchemy.exc import SQLAlchemyError

from argon2.exceptions import VerificationError, InvalidHashError

from database.connection import SessionLocal
from database.models import Admin

from backend.core.config import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from backend.core.security import (
    verify_password,
    create_access_token,
)
from backend.schemas.auth import (
    LoginRequest,
    TokenResponse,
    AdminResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

bearer_scheme = HTTPBearer(auto_error=False)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest):
    identifier = data.identifier.strip()

    try:
        with SessionLocal() as session:
            admin = session.scalar(
                select(Admin).where(
                    or_(
                        Admin.username == identifier,
                        Admin.email == identifier.lower(),
                    )
                )
            )

            if (
                not admin
                or not admin.is_active
                or not verify_password(
                    data.password,
                    admin.password_hash,
                )
            ):
                raise HTTPException(
                    status_code=401,
                    detail="Invalid username/email or password.",
                )

            token = create_access_token(admin.id)

            return TokenResponse(
                access_token=token,
                expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            )

    except HTTPException:
        raise
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Authentication service temporarily unavailable.",
        )


def get_current_admin(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            options={"require": ["exp", "sub", "iat"]},
        )

        admin_id = int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        with SessionLocal() as session:
            admin = session.get(Admin, admin_id)

            if not admin or not admin.is_active:
                raise HTTPException(
                    status_code=401,
                    detail="Admin account unavailable.",
                )

            return AdminResponse(
                id=admin.id,
                username=admin.username,
                email=admin.email,
                is_active=admin.is_active,
            )

    except HTTPException:
        raise
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Authentication service temporarily unavailable.",
        )


@router.get("/me", response_model=AdminResponse)
def get_my_account(
    current_admin: AdminResponse = Depends(get_current_admin),
):
    return current_admin
