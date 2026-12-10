"""Схемы пользователей и аутентификации."""
from pydantic import BaseModel, ConfigDict, Field


class UserRegister(BaseModel):
    """Данные для регистрации нового пользователя."""

    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    login: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=6, max_length=100)


class UserOut(BaseModel):
    """Публичное представление пользователя (без пароля)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    login: str
    role: str


class LoginRequest(BaseModel):
    """Учётные данные для входа."""

    login: str
    password: str


class TokenPair(BaseModel):
    """Пара токенов, выдаваемая при аутентификации."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AccessToken(BaseModel):
    """Обновлённый access-токен."""

    access_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Запрос на обновление access-токена."""

    refresh_token: str


class ChangePasswordRequest(BaseModel):
    """Запрос на смену пароля."""

    old_password: str
    new_password: str = Field(min_length=6, max_length=100)
