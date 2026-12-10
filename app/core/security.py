"""Безопасность: хэширование паролей и работа с JWT-токенами."""
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# Контекст хэширования паролей (алгоритм bcrypt).
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Типы токенов - защищают от подмены refresh-токена access-токеном и наоборот.
ACCESS_TOKEN_TYPE = "access"
REFRESH_TOKEN_TYPE = "refresh"


def hash_password(password: str) -> str:
    """Вернуть хэш пароля для хранения в БД."""
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Проверить пароль против сохранённого хэша."""
    return pwd_context.verify(password, password_hash)


def _create_token(subject: str, token_type: str, expires: timedelta) -> str:
    """Собрать и подписать JWT с указанным сроком жизни."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "type": token_type,
        "iat": now,
        "exp": now + expires,
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def create_access_token(user_id: int) -> str:
    """Создать короткоживущий access-токен для пользователя."""
    return _create_token(
        str(user_id),
        ACCESS_TOKEN_TYPE,
        timedelta(minutes=settings.access_token_expire_minutes),
    )


def create_refresh_token(user_id: int) -> str:
    """Создать долгоживущий refresh-токен для пользователя."""
    return _create_token(
        str(user_id),
        REFRESH_TOKEN_TYPE,
        timedelta(days=settings.refresh_token_expire_days),
    )


def decode_token(token: str, expected_type: str) -> int | None:
    """Проверить токен и вернуть id пользователя.

    Возвращает ``None``, если токен недействителен, просрочен или его тип не
    совпадает с ожидаемым.
    """
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
    except JWTError:
        return None
    if payload.get("type") != expected_type:
        return None
    subject = payload.get("sub")
    if subject is None:
        return None
    try:
        return int(subject)
    except (TypeError, ValueError):
        return None
