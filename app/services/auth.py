"""Бизнес-логика регистрации, аутентификации и работы с токенами."""
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    REFRESH_TOKEN_TYPE,
    decode_token,
    hash_password,
    verify_password,
)
from app.models import ROLE_USER, User
from app.schemas.user import UserRegister


async def register_user(db: AsyncSession, data: UserRegister) -> User:
    """Создать нового пользователя. Логин должен быть уникальным."""
    existing = await db.scalar(select(User).where(User.login == data.login))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь с таким логином уже существует",
        )
    user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        login=data.login,
        password_hash=hash_password(data.password),
        role=ROLE_USER,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def authenticate(db: AsyncSession, login: str, password: str) -> User:
    """Проверить учётные данные и вернуть пользователя."""
    user = await db.scalar(select(User).where(User.login == login))
    if user is None or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
        )
    return user


async def refresh_access_subject(db: AsyncSession, refresh_token: str) -> int:
    """Проверить refresh-токен и вернуть id пользователя для нового access-токена."""
    user_id = decode_token(refresh_token, REFRESH_TOKEN_TYPE)
    if user_id is None or await db.get(User, user_id) is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недействительный refresh-токен",
        )
    return user_id


async def change_password(
    db: AsyncSession, user: User, old_password: str, new_password: str
) -> None:
    """Сменить пароль пользователя после проверки текущего."""
    if not verify_password(old_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Неверный текущий пароль",
        )
    user.password_hash = hash_password(new_password)
    await db.commit()
