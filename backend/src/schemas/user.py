from pydantic import BaseModel, ConfigDict, EmailStr

from src.models.enums import RoleEnum


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    login: str
    email: EmailStr
    role: RoleEnum
    is_active: bool


class ToggleUserStatusRequest(BaseModel):
    is_active: bool | None = None
