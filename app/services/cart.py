"""Бизнес-логика корзины покупателя."""
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CartItem, Product
from app.schemas.cart import CartItemCreate


async def get_cart(
    db: AsyncSession,
    user_id: int,
    *,
    category_id: int | None,
    limit: int,
    offset: int,
) -> tuple[list[CartItem], int, Decimal]:
    """Вернуть страницу позиций корзины, их общее число и полную стоимость.

    Полная стоимость считается по всем позициям корзины (с учётом фильтра),
    а не только по текущей странице.
    """
    conditions = [CartItem.user_id == user_id]

    # Базовые запросы; при фильтре по категории присоединяем таблицу товаров.
    items_stmt = select(CartItem).where(*conditions)
    count_stmt = select(func.count()).select_from(CartItem).where(*conditions)
    # Для стоимости выбираем пары (цена, количество) - тип Numeric гарантирует Decimal.
    cost_stmt = (
        select(Product.price, CartItem.quantity)
        .join(Product, Product.id == CartItem.product_id)
        .where(*conditions)
    )
    if category_id is not None:
        items_stmt = items_stmt.join(Product, Product.id == CartItem.product_id).where(
            Product.category_id == category_id
        )
        count_stmt = count_stmt.join(
            Product, Product.id == CartItem.product_id
        ).where(Product.category_id == category_id)
        cost_stmt = cost_stmt.where(Product.category_id == category_id)

    total = await db.scalar(count_stmt)
    cost_rows = (await db.execute(cost_stmt)).all()
    total_cost = sum((price * quantity for price, quantity in cost_rows), Decimal("0"))
    result = await db.scalars(
        items_stmt.order_by(CartItem.id).offset(offset).limit(limit)
    )
    return list(result.all()), total or 0, total_cost


async def add_to_cart(
    db: AsyncSession, user_id: int, data: CartItemCreate
) -> CartItem:
    """Добавить товар в корзину или увеличить количество существующей позиции."""
    if await db.get(Product, data.product_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден"
        )
    item = await db.scalar(
        select(CartItem).where(
            CartItem.user_id == user_id,
            CartItem.product_id == data.product_id,
        )
    )
    if item is None:
        item = CartItem(
            user_id=user_id, product_id=data.product_id, quantity=data.quantity
        )
        db.add(item)
    else:
        item.quantity += data.quantity
    await db.commit()
    await db.refresh(item)
    return item


async def update_quantity(
    db: AsyncSession, user_id: int, item_id: int, quantity: int
) -> CartItem:
    """Изменить количество позиции корзины."""
    item = await _get_own_item(db, user_id, item_id)
    item.quantity = quantity
    await db.commit()
    await db.refresh(item)
    return item


async def remove_item(db: AsyncSession, user_id: int, item_id: int) -> None:
    """Удалить позицию корзины."""
    item = await _get_own_item(db, user_id, item_id)
    await db.delete(item)
    await db.commit()


async def _get_own_item(db: AsyncSession, user_id: int, item_id: int) -> CartItem:
    """Вернуть позицию корзины, принадлежащую пользователю, или 404."""
    item = await db.get(CartItem, item_id)
    if item is None or item.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Позиция корзины не найдена",
        )
    return item
