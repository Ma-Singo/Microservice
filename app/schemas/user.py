from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, Field, EmailStr, SecretStr

from app.models.user import UserRole


class UserBase(BaseModel):
    username: str
    email: EmailStr
    phone: str = Field(max_length=15, min_length=9)


class UserCreate(UserBase):
    password: SecretStr = Field(min_length=8, max_length=64)


class UserUpdate(BaseModel):
    username: str | None = None
    password: SecretStr | None = Field(min_length=8, max_length=64, default=None)


class UserResponse(UserBase):
    id: UUID
    is_active: bool
    is_verified: bool
    role: UserRole
    created_at: datetime

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    username: str
    password: SecretStr
