from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.models import Promotion
from app.schemas import (
    PromotionCreate,
    PromotionOut,
    PromotionPage,
    PromotionUpdate,
)

router = APIRouter(prefix="/promotions", tags=["promotions"])


@router.get("", response_model=PromotionPage)
def list_promotions(
    db: Session = Depends(get_db),
    is_active: bool | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> PromotionPage:
    query = db.query(Promotion)
    if is_active is not None:
        query = query.filter(Promotion.is_active == is_active)
    total = query.count()
    items = query.order_by(Promotion.id).offset(offset).limit(limit).all()
    return PromotionPage(items=items, total=total, limit=limit, offset=offset)


@router.get("/{promotion_id}", response_model=PromotionOut)
def get_promotion(promotion_id: int, db: Session = Depends(get_db)) -> Promotion:
    promotion = db.get(Promotion, promotion_id)
    if promotion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Акция не найдена"
        )
    return promotion


@router.post(
    "",
    response_model=PromotionOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_promotion(data: PromotionCreate, db: Session = Depends(get_db)) -> Promotion:
    promotion = Promotion(**data.model_dump())
    db.add(promotion)
    db.commit()
    db.refresh(promotion)
    return promotion


@router.patch(
    "/{promotion_id}",
    response_model=PromotionOut,
    dependencies=[Depends(require_admin)],
)
def update_promotion(
    promotion_id: int, data: PromotionUpdate, db: Session = Depends(get_db)
) -> Promotion:
    promotion = db.get(Promotion, promotion_id)
    if promotion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Акция не найдена"
        )
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(promotion, field, value)
    db.add(promotion)
    db.commit()
    db.refresh(promotion)
    return promotion


@router.delete(
    "/{promotion_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_promotion(promotion_id: int, db: Session = Depends(get_db)) -> None:
    promotion = db.get(Promotion, promotion_id)
    if promotion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Акция не найдена"
        )
    db.delete(promotion)
    db.commit()
