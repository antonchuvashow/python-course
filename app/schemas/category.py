"""Схемы категорий."""
from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    """Данные для создания категории."""

    name: str = Field(min_length=1, max_length=150)


class CategoryOut(BaseModel):
    """Представление категории."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
