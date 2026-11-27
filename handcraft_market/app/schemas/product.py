"""Каталогқа арналған Pydantic-схемалар (Create / Update / Read)."""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ---------- Санат ----------
class CategoryBase(BaseModel):
    name: str = Field(min_length=2, max_length=80, examples=["Керамика"])
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9-]+$", examples=["ceramics"])
    description: str | None = Field(default=None, max_length=255)


class CategoryCreate(CategoryBase):
    pass


class CategoryRead(CategoryBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Шебер ----------
class MasterBase(BaseModel):
    name: str = Field(min_length=2, max_length=100, examples=["Айгүл Сейітова"])
    city: str = Field(min_length=2, max_length=60, examples=["Көкшетау"])
    bio: str | None = Field(default=None, max_length=1000)


class MasterCreate(MasterBase):
    pass


class MasterRead(MasterBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Бұйым ----------
class ProductBase(BaseModel):
    title: str = Field(min_length=3, max_length=120, examples=["Киіз кілем «Қошқар мүйіз»"])
    description: str = Field(min_length=10, max_length=3000)
    material: str = Field(min_length=2, max_length=80, examples=["қой жүні"])
    price: Decimal = Field(gt=0, le=10_000_000, max_digits=10, decimal_places=2,
                           description="Бағасы, теңге")
    stock: int = Field(ge=0, le=10_000, description="Қоймадағы саны")
    image: str = Field(default="/static/img/default.svg", max_length=255)
    category_id: int = Field(gt=0)
    master_id: int = Field(gt=0)

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("атауы бос болмауы керек")
        return value.strip()


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    """Жартылай жаңарту (PATCH): барлық өріс міндетті емес."""
    title: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, min_length=10, max_length=3000)
    material: str | None = Field(default=None, min_length=2, max_length=80)
    price: Decimal | None = Field(default=None, gt=0, le=10_000_000, decimal_places=2)
    stock: int | None = Field(default=None, ge=0, le=10_000)
    image: str | None = Field(default=None, max_length=255)
    category_id: int | None = Field(default=None, gt=0)
    master_id: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class ProductRead(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime
    category: CategoryRead
    master: MasterRead
    rating: float | None = None
    reviews_count: int = 0


class ProductPage(BaseModel):
    """Беттеп шығару (пагинация) нәтижесі."""
    items: list[ProductRead]
    total: int
    page: int
    size: int
    pages: int


# ---------- Пікір ----------
class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5, description="Баға 1-ден 5-ке дейін")
    text: str = Field(min_length=5, max_length=500)


class ReviewRead(ReviewCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    author: str
    created_at: datetime
