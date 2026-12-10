"""Схемы отзывов."""
from pydantic import BaseModel, ConfigDict, Field


class ReviewCreate(BaseModel):
    """Данные для создания отзыва."""

    text: str = Field(min_length=1)


class ReviewOut(BaseModel):
    """Представление отзыва."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    user_id: int
    product_id: int
