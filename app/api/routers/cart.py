"""Маршруты корзины покупателя."""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import CartItem, User
from app.schemas.cart import CartItemCreate, CartItemOut, CartItemUpdate, CartOut
from app.services import cart as service

router = APIRouter(prefix="/cart", tags=["cart"])


@router.get("", response_model=CartOut)
async def get_cart(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    category_id: int | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> CartOut:
    """Содержимое корзины с общей стоимостью, фильтром и пагинацией."""
    items, total, total_cost = await service.get_cart(
        db, current_user.id, category_id=category_id, limit=limit, offset=offset
    )
    return CartOut(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
        total_cost=total_cost,
    )


@router.post("", response_model=CartItemOut, status_code=status.HTTP_201_CREATED)
async def add_to_cart(
    data: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartItem:
    """Добавить товар в корзину."""
    return await service.add_to_cart(db, current_user.id, data)


@router.patch("/{item_id}", response_model=CartItemOut)
async def update_cart_item(
    item_id: int,
    data: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> CartItem:
    """Изменить количество позиции корзины."""
    return await service.update_quantity(db, current_user.id, item_id, data.quantity)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_cart_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Удалить позицию из корзины."""
    await service.remove_item(db, current_user.id, item_id)
