from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate
from app.schemas.auth import TokenResponse
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)

from sqlalchemy.ext.asyncio import AsyncSession


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = UserRepository(db)

    async def register_user(self, data: UserCreate):
        if await self.repo.exists_by_email(data.email):
            raise ValueError("Email already registered")
        if await self.repo.exists_by_phone(data.phone):
            raise ValueError("Phone already registered")

        user = await self.repo.create(
            data, hash_password(data.password.get_secret_value())
        )
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def authenticate(self, username: str, password: str) -> TokenResponse:
        user = await self.repo.get_user_by_username(username)
        if not user or not verify_password(password, user.hashed_password):
            raise ValueError("Invalid username or password")
        if not user.is_active:
            raise ValueError("Account is disabled")

        return TokenResponse(
            access_token=create_access_token(str(user.id)),
            refresh_token=create_refresh_token(str(user.id)),
        )
