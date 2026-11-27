"""Санаттар мен шеберлерді басқару (оқу — барлығына, өзгерту — әкімшіге)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Category, Master, Product
from app.schemas.product import CategoryCreate, CategoryRead, MasterCreate, MasterRead
from app.security import require_admin

router = APIRouter(prefix="/api", tags=["Санаттар мен шеберлер"])


@router.get("/categories", response_model=list[CategoryRead], summary="Санаттар тізімі")
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).order_by(Category.name).all()


@router.post("/categories", response_model=CategoryRead, status_code=201,
             dependencies=[Depends(require_admin)], summary="Санат құру (әкімші)")
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
    if db.query(Category).filter((Category.name == data.name) | (Category.slug == data.slug)).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Мұндай санат бар")
    category = Category(**data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.put("/categories/{category_id}", response_model=CategoryRead,
            dependencies=[Depends(require_admin)], summary="Санатты өңдеу (әкімші)")
def update_category(category_id: int, data: CategoryCreate, db: Session = Depends(get_db)):
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Санат табылмады")
    for key, value in data.model_dump().items():
        setattr(category, key, value)
    db.commit()
    db.refresh(category)
    return category


@router.delete("/categories/{category_id}", status_code=204,
               dependencies=[Depends(require_admin)], summary="Санатты жою (әкімші)")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Санат табылмады")
    if db.query(Product).filter(Product.category_id == category_id).count():
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Санатта бұйымдар бар, алдымен оларды ауыстырыңыз")
    db.delete(category)
    db.commit()


@router.get("/masters", response_model=list[MasterRead], summary="Шеберлер тізімі")
def list_masters(db: Session = Depends(get_db)):
    return db.query(Master).order_by(Master.name).all()


@router.post("/masters", response_model=MasterRead, status_code=201,
             dependencies=[Depends(require_admin)], summary="Шебер қосу (әкімші)")
def create_master(data: MasterCreate, db: Session = Depends(get_db)):
    master = Master(**data.model_dump())
    db.add(master)
    db.commit()
    db.refresh(master)
    return master
