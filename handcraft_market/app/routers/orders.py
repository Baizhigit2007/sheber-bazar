"""Тапсырыс рәсімдеу, тапсырыстар тарихы және әкімшінің мәртебені өзгертуі."""
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CartItem, Order, OrderItem, User
from app.schemas.order import OrderCreate, OrderItemRead, OrderRead, OrderStatusUpdate
from app.security import get_current_user, require_admin

router = APIRouter(prefix="/api/orders", tags=["Тапсырыстар"])


def to_read(order: Order) -> OrderRead:
    return OrderRead(
        id=order.id, status=order.status, total=order.total, address=order.address,
        phone=order.phone, created_at=order.created_at,
        items=[OrderItemRead(product_id=i.product_id, title=i.product.title,
                             quantity=i.quantity, price=i.price) for i in order.items],
    )


@router.post("", response_model=OrderRead, status_code=201, summary="Себеттен тапсырыс рәсімдеу")
def create_order(data: OrderCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = db.query(CartItem).filter(CartItem.user_id == user.id).all()
    if not cart:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Себет бос")
    for item in cart:
        if item.quantity > item.product.stock:
            raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                f"«{item.product.title}» бұйымы қоймада жеткіліксіз")
    order = Order(user_id=user.id, address=data.address, phone=data.phone, status="new",
                  total=sum((i.product.price * i.quantity for i in cart), Decimal("0")))
    for item in cart:
        order.items.append(OrderItem(product_id=item.product_id, quantity=item.quantity,
                                     price=item.product.price))
        item.product.stock -= item.quantity   # қойма қалдығын азайту
        db.delete(item)                        # себетті тазалау
    db.add(order)
    db.commit()
    db.refresh(order)
    return to_read(order)


@router.get("/my", response_model=list[OrderRead], summary="Менің тапсырыстарым (жеке кабинет)")
def my_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    orders = db.query(Order).filter(Order.user_id == user.id).order_by(Order.id.desc()).all()
    return [to_read(o) for o in orders]


@router.get("", response_model=list[OrderRead], dependencies=[Depends(require_admin)],
            summary="Барлық тапсырыстар (әкімші)")
def all_orders(db: Session = Depends(get_db)):
    return [to_read(o) for o in db.query(Order).order_by(Order.id.desc()).all()]


@router.patch("/{order_id}/status", response_model=OrderRead, dependencies=[Depends(require_admin)],
              summary="Тапсырыс мәртебесін өзгерту (әкімші)")
def set_status(order_id: int, data: OrderStatusUpdate, db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Тапсырыс табылмады")
    order.status = data.status
    db.commit()
    db.refresh(order)
    return to_read(order)
