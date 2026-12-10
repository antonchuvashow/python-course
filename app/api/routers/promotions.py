"""Маршруты рекламных акций."""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.db.session import get_db
from app.models import Promotion
from app.schemas.common import Page
from app.schemas.promotion import PromotionCreate, PromotionOut, PromotionUpdate
from app.services import promotions as service

router = APIRouter(prefix="/promotions", tags=["promotions"])


@router.get("", response_model=Page[PromotionOut])
async def list_promotions(
    db: AsyncSession = Depends(get_db),
    is_active: bool | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> Page[PromotionOut]:
    """Список акций с фильтром по активности и пагинацией."""
    items, total = await service.list_promotions(
        db, is_active=is_active, limit=limit, offset=offset
    )
    return Page(items=items, total=total, limit=limit, offset=offset)


@router.get("/{promotion_id}", response_model=PromotionOut)
async def get_promotion(
    promotion_id: int, db: AsyncSession = Depends(get_db)
) -> Promotion:
    """Вернуть акцию по идентификатору."""
    return await service.get_promotion(db, promotion_id)


@router.post(
    "",
    response_model=PromotionOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_promotion(
    data: PromotionCreate, db: AsyncSession = Depends(get_db)
) -> Promotion:
    """Создать акцию (только администратор)."""
    return await service.create_promotion(db, data)


@router.patch(
    "/{promotion_id}",
    response_model=PromotionOut,
    dependencies=[Depends(require_admin)],
)
async def update_promotion(
    promotion_id: int, data: PromotionUpdate, db: AsyncSession = Depends(get_db)
) -> Promotion:
    """Отредактировать акцию (только администратор)."""
    return await service.update_promotion(db, promotion_id, data)


@router.delete(
    "/{promotion_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_promotion(
    promotion_id: int, db: AsyncSession = Depends(get_db)
) -> None:
    """Удалить акцию (только администратор)."""
    await service.delete_promotion(db, promotion_id)
