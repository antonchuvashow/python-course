"""Маршруты каталога товаров и отзывов к ним."""
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models import Product, Review, User
from app.schemas.common import Page
from app.schemas.product import ProductCreate, ProductOut, ProductUpdate
from app.schemas.review import ReviewCreate, ReviewOut
from app.services import products as service
from app.services import reviews as review_service

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=Page[ProductOut])
async def list_products(
    db: AsyncSession = Depends(get_db),
    category_id: int | None = Query(default=None),
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    min_rating: Decimal | None = Query(default=None, ge=0, le=5),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> Page[ProductOut]:
    """Список товаров с фильтрами по категории, цене, рейтингу и пагинацией."""
    items, total = await service.list_products(
        db,
        category_id=category_id,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        limit=limit,
        offset=offset,
    )
    return Page(items=items, total=total, limit=limit, offset=offset)


@router.get("/{product_id}", response_model=ProductOut)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)) -> Product:
    """Карточка товара по идентификатору."""
    return await service.get_product(db, product_id)


@router.post(
    "",
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_product(
    data: ProductCreate, db: AsyncSession = Depends(get_db)
) -> Product:
    """Добавить товар (только администратор)."""
    return await service.create_product(db, data)


@router.patch(
    "/{product_id}",
    response_model=ProductOut,
    dependencies=[Depends(require_admin)],
)
async def update_product(
    product_id: int, data: ProductUpdate, db: AsyncSession = Depends(get_db)
) -> Product:
    """Отредактировать товар (только администратор)."""
    return await service.update_product(db, product_id, data)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)) -> None:
    """Удалить товар (только администратор)."""
    await service.delete_product(db, product_id)


@router.get("/{product_id}/reviews", response_model=Page[ReviewOut])
async def list_reviews(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> Page[ReviewOut]:
    """Список отзывов по товару с пагинацией."""
    items, total = await review_service.list_reviews(
        db, product_id, limit=limit, offset=offset
    )
    return Page(items=items, total=total, limit=limit, offset=offset)


@router.post(
    "/{product_id}/reviews",
    response_model=ReviewOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_review(
    product_id: int,
    data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Review:
    """Оставить отзыв к товару (требуется авторизация)."""
    return await review_service.create_review(db, product_id, current_user.id, data)
