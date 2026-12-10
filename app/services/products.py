"""Бизнес-логика каталога товаров."""
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Product
from app.schemas.product import ProductCreate, ProductUpdate
from app.services.categories import ensure_category_exists


async def list_products(
    db: AsyncSession,
    *,
    category_id: int | None,
    min_price: Decimal | None,
    max_price: Decimal | None,
    min_rating: Decimal | None,
    limit: int,
    offset: int,
) -> tuple[list[Product], int]:
    """Вернуть страницу товаров и общее число записей с учётом фильтров."""
    # Собираем условия фильтрации по категории, цене и рейтингу.
    conditions = []
    if category_id is not None:
        conditions.append(Product.category_id == category_id)
    if min_price is not None:
        conditions.append(Product.price >= min_price)
    if max_price is not None:
        conditions.append(Product.price <= max_price)
    if min_rating is not None:
        conditions.append(Product.rating >= min_rating)

    total = await db.scalar(
        select(func.count()).select_from(Product).where(*conditions)
    )
    result = await db.scalars(
        select(Product)
        .where(*conditions)
        .order_by(Product.id)
        .offset(offset)
        .limit(limit)
    )
    return list(result.all()), total or 0


async def get_product(db: AsyncSession, product_id: int) -> Product:
    """Вернуть товар по идентификатору или 404."""
    product = await db.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден"
        )
    return product


async def create_product(db: AsyncSession, data: ProductCreate) -> Product:
    """Создать товар, предварительно проверив категорию."""
    await ensure_category_exists(db, data.category_id)
    product = Product(**data.model_dump())
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return product


async def update_product(
    db: AsyncSession, product_id: int, data: ProductUpdate
) -> Product:
    """Частично обновить товар."""
    product = await get_product(db, product_id)
    payload = data.model_dump(exclude_unset=True)
    if "category_id" in payload:
        await ensure_category_exists(db, payload["category_id"])
    for field, value in payload.items():
        setattr(product, field, value)
    await db.commit()
    await db.refresh(product)
    return product


async def delete_product(db: AsyncSession, product_id: int) -> None:
    """Удалить товар по идентификатору."""
    product = await get_product(db, product_id)
    await db.delete(product)
    await db.commit()
