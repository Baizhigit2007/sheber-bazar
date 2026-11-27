"""Сайт беттері: Jinja2 шаблондарын серверде рендерлеу."""
from decimal import Decimal, InvalidOperation

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Category
from app.routers.products import get_product_or_404, list_products, list_reviews, to_read

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory="app/templates")


def _dec(value: str | None):
    try:
        return Decimal(value) if value not in (None, "") else None
    except InvalidOperation:
        return None


@router.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)):
    p = request.query_params
    q = p.get("q") or None
    if q is not None and len(q) < 2:
        q = None
    cat = int(p["category_id"]) if p.get("category_id", "").isdigit() else None
    minp, maxp = _dec(p.get("min_price")), _dec(p.get("max_price"))
    if minp is not None and maxp is not None and minp > maxp:
        minp, maxp = maxp, minp
    sort = p.get("sort") if p.get("sort") in ("new", "price_asc", "price_desc", "title") else "new"
    page = int(p["page"]) if p.get("page", "").isdigit() and int(p["page"]) > 0 else 1
    result = list_products(q=q, category_id=cat, master_id=None, min_price=minp, max_price=maxp,
                           sort=sort, page=page, size=8, db=db)
    categories = db.query(Category).order_by(Category.name).all()
    return templates.TemplateResponse(request, "index.html", {
        "result": result, "categories": categories,
        "f": {"q": q or "", "category_id": cat, "min_price": p.get("min_price", ""),
              "max_price": p.get("max_price", ""), "sort": sort},
    })


@router.get("/product/{product_id}", response_class=HTMLResponse)
def product_page(product_id: int, request: Request, db: Session = Depends(get_db)):
    product = to_read(get_product_or_404(product_id, db), db)
    reviews = list_reviews(product_id, db)
    return templates.TemplateResponse(request, "product.html", {"p": product, "reviews": reviews})


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {})


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html", {})


@router.get("/cart", response_class=HTMLResponse)
def cart_page(request: Request):
    return templates.TemplateResponse(request, "cart.html", {})


@router.get("/account", response_class=HTMLResponse)
def account_page(request: Request):
    return templates.TemplateResponse(request, "account.html", {})


@router.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "admin.html", {
        "categories": db.query(Category).order_by(Category.name).all()})
