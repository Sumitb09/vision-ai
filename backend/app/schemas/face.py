"""Face-authentication API schemas."""

from pydantic import BaseModel, EmailStr, Field


class FaceRegistrationRequest(BaseModel):
    """Face registration payload."""

    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    image: str = Field(min_length=1)


class FaceLoginRequest(BaseModel):
    """Face login payload."""

    image: str = Field(min_length=1)


class UserResponse(BaseModel):
    """Public user representation."""

    id: int
    name: str
    email: EmailStr

    model_config = {"from_attributes": True}


class RegistrationResponse(BaseModel):
    """Successful face registration response."""

    success: bool = True
    user_id: int
    message: str


class LoginResponse(BaseModel):
    """Successful face login response."""

    success: bool = True
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
