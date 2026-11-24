from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import CartItem, Product, User
from app.schemas import CartItemCreate, CartItemOut, CartItemUpdate, CartOut

router = APIRouter(prefix="/cart", tags=["cart"])


@router.get("", response_model=CartOut)
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    category_id: int | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> CartOut:
    query = db.query(CartItem).filter(CartItem.user_id == current_user.id)
    if category_id is not None:
        query = query.join(Product).filter(Product.category_id == category_id)

    total = query.count()
    items = query.order_by(CartItem.id).offset(offset).limit(limit).all()

    total_cost = Decimal("0")
    for item in query.all():
        if item.product is not None:
            total_cost += item.product.price * item.quantity

    return CartOut(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
        total_cost=total_cost,
    )


@router.post("", response_model=CartItemOut, status_code=status.HTTP_201_CREATED)
def add_to_cart(
    data: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CartItem:
    if db.get(Product, data.product_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден"
        )
    item = (
        db.query(CartItem)
        .filter(
            CartItem.user_id == current_user.id,
            CartItem.product_id == data.product_id,
        )
        .first()
    )
    if item is None:
        item = CartItem(
            user_id=current_user.id,
            product_id=data.product_id,
            quantity=data.quantity,
        )
        db.add(item)
    else:
        item.quantity += data.quantity
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{item_id}", response_model=CartItemOut)
def update_cart_item(
    item_id: int,
    data: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CartItem:
    item = _get_own_item(db, item_id, current_user)
    item.quantity = data.quantity
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_cart_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    item = _get_own_item(db, item_id, current_user)
    db.delete(item)
    db.commit()


def _get_own_item(db: Session, item_id: int, current_user: User) -> CartItem:
    item = db.get(CartItem, item_id)
    if item is None or item.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Позиция корзины не найдена",
        )
    return item
