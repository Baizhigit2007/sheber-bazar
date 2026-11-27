"""Таңдаулы бұйымдар тізімі (wishlist) — қосымша функционал."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Product, User, WishlistItem
from app.routers.products import to_read
from app.schemas.product import ProductRead
from app.security import get_current_user

router = APIRouter(prefix="/api/wishlist", tags=["Таңдаулылар"])


@router.get("", response_model=list[ProductRead], summary="Таңдаулылар тізімі")
def get_wishlist(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(WishlistItem).filter(WishlistItem.user_id == user.id).all()
    return [to_read(i.product, db) for i in items]


@router.post("/{product_id}", status_code=201, summary="Таңдаулыларға қосу")
def add_to_wishlist(product_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if db.get(Product, product_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Бұйым табылмады")
    if not db.query(WishlistItem).filter_by(user_id=user.id, product_id=product_id).first():
        db.add(WishlistItem(user_id=user.id, product_id=product_id))
        db.commit()
    return {"detail": "Таңдаулыларға қосылды"}


@router.delete("/{product_id}", status_code=204, summary="Таңдаулылардан алып тастау")
def remove_from_wishlist(product_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.query(WishlistItem).filter_by(user_id=user.id, product_id=product_id).first()
    if item:
        db.delete(item)
        db.commit()
