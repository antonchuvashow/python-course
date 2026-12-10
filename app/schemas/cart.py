"""Схемы корзины."""
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CartItemCreate(BaseModel):
    """Данные для добавления товара в корзину."""

    product_id: int
    quantity: int = Field(default=1, ge=1)


class CartItemUpdate(BaseModel):
    """Данные для изменения количества позиции корзины."""

    quantity: int = Field(ge=1)


class CartItemOut(BaseModel):
    """Представление позиции корзины."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity: int


class CartOut(BaseModel):
    """Содержимое корзины с пагинацией и общей стоимостью."""

    items: list[CartItemOut]
    total: int
    limit: int
    offset: int
    total_cost: Decimal
