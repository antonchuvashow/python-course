"""Маршруты категорий товаров."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.db.session import get_db
from app.models import Category
from app.schemas.category import CategoryCreate, CategoryOut
from app.services import categories as service

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryOut])
async def list_categories(db: AsyncSession = Depends(get_db)) -> list[Category]:
    """Вернуть список всех категорий."""
    return await service.list_categories(db)


@router.post(
    "",
    response_model=CategoryOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_category(
    data: CategoryCreate, db: AsyncSession = Depends(get_db)
) -> Category:
    """Создать категорию (только администратор)."""
    return await service.create_category(db, data)


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_category(
    category_id: int, db: AsyncSession = Depends(get_db)
) -> None:
    """Удалить категорию (только администратор)."""
    await service.delete_category(db, category_id)
