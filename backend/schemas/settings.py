from pydantic import BaseModel, Field, ConfigDict


class GymSettingsUpdate(BaseModel):
    gym_name: str | None = Field(default=None, max_length=150)
    owner_name: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=255)
    address: str | None = Field(default=None, max_length=500)
    currency: str | None = Field(default=None, max_length=10)
    timezone: str | None = Field(default=None, max_length=50)


class GymSettingsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    gym_name: str
    owner_name: str
    phone: str
    email: str
    address: str
    currency: str
    timezone: str
