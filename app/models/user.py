import enum

from sqlalchemy import Boolean, Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import UUIDModel


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"


class User(UUIDModel):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True, unique=True
    )
    username: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True, unique=True
    )

    phone: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True, unique=True
    )
    hashed_password: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(
        Enum(UserRole, name="userrole", values_callable=lambda e: [m.value for m in e]),
        nullable=False,
        default=UserRole.USER,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
