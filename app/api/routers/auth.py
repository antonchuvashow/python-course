"""Маршруты регистрации, аутентификации и управления токенами."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.security import create_access_token, create_refresh_token
from app.db.session import get_db
from app.models import User
from app.schemas.user import (
    AccessToken,
    ChangePasswordRequest,
    LoginRequest,
    RefreshRequest,
    TokenPair,
    UserOut,
    UserRegister,
)
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(data: UserRegister, db: AsyncSession = Depends(get_db)) -> User:
    """Зарегистрировать нового пользователя."""
    return await auth_service.register_user(db, data)


@router.post("/login", response_model=TokenPair)
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenPair:
    """Аутентифицировать пользователя и выдать пару токенов."""
    user = await auth_service.authenticate(db, data.login, data.password)
    return TokenPair(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


@router.post("/refresh", response_model=AccessToken)
async def refresh(
    data: RefreshRequest, db: AsyncSession = Depends(get_db)
) -> AccessToken:
    """Выдать новый access-токен по действующему refresh-токену."""
    user_id = await auth_service.refresh_access_subject(db, data.refresh_token)
    return AccessToken(access_token=create_access_token(user_id))


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Сменить пароль текущего пользователя."""
    await auth_service.change_password(
        db, current_user, data.old_password, data.new_password
    )


@router.get("/me", response_model=UserOut)
async def me(current_user: User = Depends(get_current_user)) -> User:
    """Вернуть данные текущего пользователя."""
    return current_user
