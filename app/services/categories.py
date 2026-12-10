"""Бизнес-логика работы с категориями."""
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Category
from app.schemas.category import CategoryCreate


async def list_categories(db: AsyncSession) -> list[Category]:
    """Вернуть все категории, упорядоченные по идентификатору."""
    result = await db.scalars(select(Category).order_by(Category.id))
    return list(result.all())


async def create_category(db: AsyncSession, data: CategoryCreate) -> Category:
    """Создать категорию с уникальным названием."""
    existing = await db.scalar(select(Category).where(Category.name == data.name))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Категория с таким названием уже существует",
        )
    category = Category(name=data.name)
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


async def delete_category(db: AsyncSession, category_id: int) -> None:
    """Удалить категорию по идентификатору."""
    category = await db.get(Category, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена"
        )
    await db.delete(category)
    await db.commit()


async def ensure_category_exists(db: AsyncSession, category_id: int | None) -> None:
    """Проверить, что категория существует (если указана)."""
    if category_id is not None and await db.get(Category, category_id) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Категория не найдена"
        )
