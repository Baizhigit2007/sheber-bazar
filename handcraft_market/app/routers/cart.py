"""Сатып алу себеті: қосу, санын өзгерту, жою."""
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CartItem, Product, User
from app.routers.products import to_read
from app.schemas.order import CartItemAdd, CartItemRead, CartItemUpdate, CartRead
from app.security import get_current_user

router = APIRouter(prefix="/api/cart", tags=["Себет"])


def build_cart(user: User, db: Session) -> CartRead:
    items = db.query(CartItem).filter(CartItem.user_id == user.id).all()
    rows = [CartItemRead(product=to_read(i.product, db), quantity=i.quantity,
                         subtotal=i.product.price * i.quantity) for i in items]
    return CartRead(items=rows, total=sum((r.subtotal for r in rows), Decimal("0")),
                    count=sum(r.quantity for r in rows))


@router.get("", response_model=CartRead, summary="Себетті көру")
def get_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return build_cart(user, db)


@router.post("/items", response_model=CartRead, status_code=201, summary="Себетке бұйым қосу")
def add_item(data: CartItemAdd, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    product = db.get(Product, data.product_id)
    if product is None or not product.is_active:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Бұйым табылмады")
    item = db.query(CartItem).filter_by(user_id=user.id, product_id=data.product_id).first()
    new_qty = (item.quantity if item else 0) + data.quantity
    if new_qty > product.stock:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Қоймада тек {product.stock} дана бар")
    if item:
        item.quantity = new_qty
    else:
        db.add(CartItem(user_id=user.id, product_id=data.product_id, quantity=data.quantity))
    db.commit()
    return build_cart(user, db)


@router.patch("/items/{product_id}", response_model=CartRead, summary="Санын өзгерту")
def update_item(product_id: int, data: CartItemUpdate, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    item = db.query(CartItem).filter_by(user_id=user.id, product_id=product_id).first()
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Бұл бұйым себетте жоқ")
    if data.quantity > item.product.stock:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Қоймада тек {item.product.stock} дана бар")
    item.quantity = data.quantity
    db.commit()
    return build_cart(user, db)


@router.delete("/items/{product_id}", response_model=CartRead, summary="Себеттен жою")
def remove_item(product_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(CartItem).filter_by(user_id=user.id, product_id=product_id).first()
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Бұл бұйым себетте жоқ")
    db.delete(item)
    db.commit()
    return build_cart(user, db)
