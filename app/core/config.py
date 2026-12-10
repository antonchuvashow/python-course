"""Конфигурация приложения.

Настройки читаются из переменных окружения (или файла ``.env``) с помощью
``pydantic-settings``. Значения по умолчанию рассчитаны на запуск в
docker-compose.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Параметры приложения."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Асинхронный URL подключения к БД (драйвер asyncpg для PostgreSQL).
    database_url: str = "postgresql+asyncpg://shop:shop@localhost:5432/shop"

    # Параметры JWT.
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7


# Единый экземпляр настроек, импортируемый по всему проекту.
settings = Settings()
