from fastapi import FastAPI

from backend.core.config import APP_NAME, APP_VERSION

from backend.api.routes.health import router as health_router
from backend.api.routes.auth import router as auth_router
from backend.api.routes.members import router as members_router
from backend.api.routes.trainers import router as trainers_router
from backend.api.routes.plans import router as plans_router
from backend.api.routes.memberships import router as memberships_router
from backend.api.routes.payments import router as payments_router

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Secure backend API for FitFlow Gym Management.",
    docs_url="/docs",
    redoc_url=None,
)


app.include_router(health_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(members_router, prefix="/api/v1")
app.include_router(trainers_router, prefix="/api/v1")
app.include_router(plans_router, prefix="/api/v1")
app.include_router(memberships_router, prefix="/api/v1")
app.include_router(payments_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "message": "FitFlow API is running.",
    }
