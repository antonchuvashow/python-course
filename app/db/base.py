"""Декларативная база для всех ORM-моделей."""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Базовый класс моделей SQLAlchemy."""
