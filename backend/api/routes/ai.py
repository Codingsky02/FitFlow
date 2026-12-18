
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.api.routes.auth import get_current_admin
from backend.schemas.auth import AdminResponse

router = APIRouter(
    prefix="/ai",
    tags=["AI Copilot"],
)


class CopilotRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    history: list[dict[str, str]] = Field(
        default_factory=list,
        max_length=40,
    )


class CopilotResponse(BaseModel):
    response: str


@router.post(
    "/copilot",
    response_model=CopilotResponse,
)
def copilot_endpoint(
    data: CopilotRequest,
    current_admin: AdminResponse = Depends(get_current_admin),
):
    if not data.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty.",
        )

    try:
        # Import lazily so a missing Gemini key does not
        # prevent the rest of the backend from starting.
        from ai.copilot_service import ask_fitflow

        response = ask_fitflow(
            data.question,
            data.history,
        )

        return {"response": response}

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="FitFlow AI could not process this request.",
        )
