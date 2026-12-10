"""Схемы товаров."""
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    """Данные для создания товара."""

    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    price: Decimal = Field(ge=0)
    rating: Decimal = Field(default=Decimal("0"), ge=0, le=5)
    category_id: int | None = None


class ProductUpdate(BaseModel):
    """Данные для частичного обновления товара (все поля опциональны)."""

    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    price: Decimal | None = Field(default=None, ge=0)
    rating: Decimal | None = Field(default=None, ge=0, le=5)
    category_id: int | None = None


class ProductOut(BaseModel):
    """Представление товара."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    price: Decimal
    rating: Decimal
    category_id: int | None
