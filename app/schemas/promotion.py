"""Схемы рекламных акций."""
from pydantic import BaseModel, ConfigDict, Field


class PromotionCreate(BaseModel):
    """Данные для создания акции."""

    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    is_active: bool = True


class PromotionUpdate(BaseModel):
    """Данные для частичного обновления акции."""

    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    is_active: bool | None = None


class PromotionOut(BaseModel):
    """Представление акции."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    is_active: bool
