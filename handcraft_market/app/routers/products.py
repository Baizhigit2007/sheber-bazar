"""Бұйымдар каталогы: іздеу, сүзгілеу, сұрыптау, пагинация және CRUD."""
import math
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Category, Master, Product, Review, User
from app.schemas.product import (ProductCreate, ProductPage, ProductRead, ProductUpdate,
                                 ReviewCreate, ReviewRead)
from app.security import get_current_user, require_admin

router = APIRouter(prefix="/api/products", tags=["Бұйымдар"])

SORTS = {
    "new": Product.id.desc(),
    "price_asc": Product.price.asc(),
    "price_desc": Product.price.desc(),
    "title": Product.title.asc(),
}


def to_read(product: Product, db: Session) -> ProductRead:
    """ORM-объектіні рейтингімен бірге схемаға түрлендіру."""
    avg, count = db.query(func.avg(Review.rating), func.count(Review.id)) \
        .filter(Review.product_id == product.id).one()
    data = ProductRead.model_validate(product)
    data.rating = round(float(avg), 1) if avg is not None else None
    data.reviews_count = count
    return data


def get_product_or_404(product_id: int, db: Session) -> Product:
    product = db.query(Product).options(joinedload(Product.category), joinedload(Product.master)) \
        .filter(Product.id == product_id).first()
    if product is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Бұйым табылмады")
    return product


def check_relations(db: Session, category_id: int | None, master_id: int | None):
    if category_id is not None and db.get(Category, category_id) is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Көрсетілген санат жоқ")
    if master_id is not None and db.get(Master, master_id) is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Көрсетілген шебер жоқ")


@router.get("", response_model=ProductPage, summary="Каталог: іздеу, сүзгі, пагинация")
def list_products(
    q: str | None = Query(None, min_length=2, max_length=50, description="Атауы бойынша іздеу"),
    category_id: int | None = Query(None, gt=0),
    master_id: int | None = Query(None, gt=0),
    min_price: Decimal | None = Query(None, ge=0),
    max_price: Decimal | None = Query(None, ge=0),
    sort: Literal["new", "price_asc", "price_desc", "title"] = "new",
    page: int = Query(1, ge=1),
    size: int = Query(8, ge=1, le=50),
    db: Session = Depends(get_db),
):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(422,
                            "min_price мәні max_price мәнінен үлкен болмауы керек")
    query = db.query(Product).options(joinedload(Product.category), joinedload(Product.master)) \
        .filter(Product.is_active.is_(True))
    if q:
        query = query.filter(Product.title.ilike(f"%{q}%"))
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if master_id:
        query = query.filter(Product.master_id == master_id)
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    total = query.count()
    items = query.order_by(SORTS[sort]).offset((page - 1) * size).limit(size).all()
    return ProductPage(items=[to_read(p, db) for p in items], total=total, page=page, size=size,
                       pages=max(1, math.ceil(total / size)))


@router.get("/{product_id}", response_model=ProductRead, summary="Бір бұйымның толық сипаттамасы")
def get_product(product_id: int, db: Session = Depends(get_db)):
    return to_read(get_product_or_404(product_id, db), db)


@router.post("", response_model=ProductRead, status_code=201,
             dependencies=[Depends(require_admin)], summary="Бұйым қосу (әкімші)")
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    check_relations(db, data.category_id, data.master_id)
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    return to_read(get_product_or_404(product.id, db), db)


@router.patch("/{product_id}", response_model=ProductRead,
              dependencies=[Depends(require_admin)], summary="Бұйымды өңдеу (әкімші)")
def update_product(product_id: int, data: ProductUpdate, db: Session = Depends(get_db)):
    product = get_product_or_404(product_id, db)
    changes = data.model_dump(exclude_unset=True)
    check_relations(db, changes.get("category_id"), changes.get("master_id"))
    for key, value in changes.items():
        setattr(product, key, value)
    db.commit()
    return to_read(get_product_or_404(product_id, db), db)


@router.delete("/{product_id}", status_code=204,
               dependencies=[Depends(require_admin)], summary="Бұйымды жою (әкімші)")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = get_product_or_404(product_id, db)
    db.delete(product)
    db.commit()


@router.get("/{product_id}/reviews", response_model=list[ReviewRead], summary="Бұйымға пікірлер")
def list_reviews(product_id: int, db: Session = Depends(get_db)):
    get_product_or_404(product_id, db)
    reviews = db.query(Review).filter(Review.product_id == product_id) \
        .order_by(Review.created_at.desc()).all()
    return [ReviewRead(id=r.id, user_id=r.user_id, author=r.user.full_name, rating=r.rating,
                       text=r.text, created_at=r.created_at) for r in reviews]


@router.post("/{product_id}/reviews", response_model=ReviewRead, status_code=201,
             summary="Пікір қалдыру (тіркелген пайдаланушы)")
def add_review(product_id: int, data: ReviewCreate, db: Session = Depends(get_db),
               user: User = Depends(get_current_user)):
    get_product_or_404(product_id, db)
    if db.query(Review).filter_by(product_id=product_id, user_id=user.id).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Сіз бұл бұйымға пікір қалдырғансыз")
    review = Review(product_id=product_id, user_id=user.id, **data.model_dump())
    db.add(review)
    db.commit()
    db.refresh(review)
    return ReviewRead(id=review.id, user_id=user.id, author=user.full_name, rating=review.rating,
                      text=review.text, created_at=review.created_at)
