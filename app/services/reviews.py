"""Бизнес-логика отзывов о товарах."""
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Review
from app.schemas.review import ReviewCreate
from app.services.products import get_product


async def list_reviews(
    db: AsyncSession, product_id: int, *, limit: int, offset: int
) -> tuple[list[Review], int]:
    """Вернуть страницу отзывов по товару (с проверкой существования товара)."""
    await get_product(db, product_id)
    condition = Review.product_id == product_id

    total = await db.scalar(
        select(func.count()).select_from(Review).where(condition)
    )
    result = await db.scalars(
        select(Review)
        .where(condition)
        .order_by(Review.id.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(result.all()), total or 0


async def create_review(
    db: AsyncSession, product_id: int, user_id: int, data: ReviewCreate
) -> Review:
    """Добавить отзыв пользователя к товару."""
    await get_product(db, product_id)
    review = Review(text=data.text, user_id=user_id, product_id=product_id)
    db.add(review)
    await db.commit()
    await db.refresh(review)
    return review
