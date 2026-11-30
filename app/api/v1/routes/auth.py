from typing import Annotated

from app.core.security import create_access_token, create_refresh_token, decode_token
from app.schemas.user import LoginRequest, UserResponse, UserCreate
from app.schemas.auth import TokenResponse, RefreshTokenRequest
from app.api.dependencies import DBSession
from app.services.user_service import UserService

from fastapi import APIRouter, status, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def login_for_access_token(
    db: DBSession, formdata: Annotated[OAuth2PasswordRequestForm, Depends()]
) -> TokenResponse:
    token = await UserService(db).authenticate(formdata.username, formdata.password)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password",
        )
    return token


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def register(payload: UserCreate, db: DBSession) -> UserResponse:
    try:
        user = await UserService(db).register_user(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    return UserResponse.model_validate(user)


@router.post("/login", response_model=TokenResponse)
async def authenticate(payload: LoginRequest, db: DBSession) -> TokenResponse:
    try:
        return await UserService(db).authenticate(
            payload.username, payload.password.get_secret_value()
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(payload: RefreshTokenRequest) -> TokenResponse:
    try:
        data = decode_token(payload.refresh_token)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )
    if data.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Wrong token type"
        )
    user = data["sub"]
    return TokenResponse(
        access_token=create_access_token(user), refresh_token=create_refresh_token(user)
    )
