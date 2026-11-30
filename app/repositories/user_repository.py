from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional, Sequence

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession


from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class UserRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_user_by_phone(self, phone: str) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.phone == phone))
        return result.scalar_one_or_none()

    async def get_user_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_user_by_email(self, email: str) -> Optional[User]:
        result = await self.db.execute(
            select(User).where(User.email == email.lower().strip())
        )
        return result.scalar_one_or_none()

    async def get_user_by_username(self, username: str) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    async def get_users(
        self, *, skip: int = 0, limit: int = 100, only_active: bool = False
    ) -> Sequence[User]:
        stmt = select(User).order_by(User.id).offset(skip).limit(limit)
        if only_active:
            stmt = stmt.where(User.is_active.is_(True))
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def exists_by_phone(self, phone: str) -> bool:
        result = await self.db.execute(select(User).where(User.phone == phone).limit(1))
        return result.scalar_one_or_none() is not None

    async def exists_by_email(self, email: str) -> bool:
        result = await self.db.execute(
            select(User).where(User.email == email.lower().strip()).limit(1)
        )
        return result.scalar_one_or_none() is not None

    async def create(self, data: UserCreate, hashed_password: str) -> User:
        user = User(
            email=data.email,
            hashed_password=hashed_password,
            username=data.username,
            phone=data.phone,
        )
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def update(self, user_id: uuid.UUID, data: UserUpdate) -> Optional[User]:
        payload = data.model_dump(exclude_unset=True, exclude_none=True)
        if not payload:
            return await self.get_user_by_id(user_id)

        if "email" in payload:
            payload["email"] = payload["email"].lower().strip()
        payload["updated_at"] = datetime.now(timezone.utc)

        await self.db.execute(update(User).where(User.id == user_id).values(**payload))

        return await self.get_user_by_id(user_id)

    async def set_active(self, user_id: uuid.UUID, is_active: bool) -> Optional[User]:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(is_active=is_active, updated_at=datetime.now(timezone.utc))
        )
        return await self.get_user_by_id(user_id)

    async def set_password(self, user_id: uuid.UUID, hashed_password: str) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(
                hashed_password=hashed_password,
                updated_at=datetime.now(timezone.utc),
            )
        )

    async def delete(self, user_id: uuid.UUID) -> bool:
        user = await self.get_user_by_id(user_id)
        if user is None:
            return False
        await self.db.delete(user)
        return True
