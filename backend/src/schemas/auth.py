from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    login: str = Field(min_length=3, max_length=64)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    login: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ActivationResponse(BaseModel):
    message: str
    activation_link: str
