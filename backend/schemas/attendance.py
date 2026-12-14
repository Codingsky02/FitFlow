from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class AttendanceCheckIn(BaseModel):
    member_id: int = Field(gt=0)
    notes: str | None = Field(default=None, max_length=300)
    check_in_time: datetime | None = None


class AttendanceCheckOut(BaseModel):
    check_out_time: datetime | None = None


class AttendanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    member_id: int
    check_in: datetime
    check_out: datetime | None
    notes: str | None
