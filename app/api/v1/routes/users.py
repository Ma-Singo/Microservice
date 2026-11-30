from fastapi import APIRouter, status

from app.api.dependencies import CurrentUser, DBSession
from app.schemas.user import UserResponse, UserUpdate
from app.services.user_service import UserService


router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.patch("/me", response_model=UserResponse)
async def update_me(
    payload: UserUpdate, current_user: CurrentUser, db: DBSession
) -> UserResponse:
    user = await UserService(db).repo.update(current_user.id, payload)
    return UserResponse.model_validate(user)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(current_user: CurrentUser, db: DBSession) -> None:
    await UserService(db).repo.set_active(current_user.id, False)
