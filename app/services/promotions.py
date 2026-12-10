"""Бизнес-логика рекламных акций."""
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Promotion
from app.schemas.promotion import PromotionCreate, PromotionUpdate


async def list_promotions(
    db: AsyncSession, *, is_active: bool | None, limit: int, offset: int
) -> tuple[list[Promotion], int]:
    """Вернуть страницу акций с опциональным фильтром по активности."""
    conditions = []
    if is_active is not None:
        conditions.append(Promotion.is_active == is_active)

    total = await db.scalar(
        select(func.count()).select_from(Promotion).where(*conditions)
    )
    result = await db.scalars(
        select(Promotion)
        .where(*conditions)
        .order_by(Promotion.id)
        .offset(offset)
        .limit(limit)
    )
    return list(result.all()), total or 0


async def get_promotion(db: AsyncSession, promotion_id: int) -> Promotion:
    """Вернуть акцию по идентификатору или 404."""
    promotion = await db.get(Promotion, promotion_id)
    if promotion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Акция не найдена"
        )
    return promotion


async def create_promotion(db: AsyncSession, data: PromotionCreate) -> Promotion:
    """Создать рекламную акцию."""
    promotion = Promotion(**data.model_dump())
    db.add(promotion)
    await db.commit()
    await db.refresh(promotion)
    return promotion


async def update_promotion(
    db: AsyncSession, promotion_id: int, data: PromotionUpdate
) -> Promotion:
    """Частично обновить акцию."""
    promotion = await get_promotion(db, promotion_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(promotion, field, value)
    await db.commit()
    await db.refresh(promotion)
    return promotion


async def delete_promotion(db: AsyncSession, promotion_id: int) -> None:
    """Удалить акцию по идентификатору."""
    promotion = await get_promotion(db, promotion_id)
    await db.delete(promotion)
    await db.commit()
