"""Себет, тапсырыс және таңдаулылар схемалары."""
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.product import ProductRead

OrderStatus = Literal["new", "paid", "shipped", "done", "cancelled"]


class CartItemAdd(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(default=1, ge=1, le=99)


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1, le=99, description="Жаңа саны (1–99)")


class CartItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    product: ProductRead
    quantity: int
    subtotal: Decimal


class CartRead(BaseModel):
    items: list[CartItemRead]
    total: Decimal
    count: int


class OrderCreate(BaseModel):
    address: str = Field(min_length=10, max_length=255, examples=["Көкшетау қ., Абай к-сі, 76, 12-пәтер"])
    phone: str = Field(pattern=r"^\+7\d{10}$", examples=["+77011234567"],
                       description="Телефон +7XXXXXXXXXX форматында")


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    product_id: int
    title: str
    quantity: int
    price: Decimal


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: OrderStatus
    total: Decimal
    address: str
    phone: str
    created_at: datetime
    items: list[OrderItemRead]


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
