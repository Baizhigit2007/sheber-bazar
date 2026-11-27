"""Пайдаланушы мен аутентификацияға арналған Pydantic-схемалар."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    email: EmailStr = Field(description="Электрондық пошта")
    full_name: str = Field(min_length=2, max_length=100, description="Аты-жөні")
    password: str = Field(min_length=8, max_length=64, description="Құпиясөз")

    @field_validator("password")
    @classmethod
    def password_strength(cls, value: str) -> str:
        if not any(ch.isdigit() for ch in value) or not any(ch.isalpha() for ch in value):
            raise ValueError("құпиясөзде кемінде бір әріп және бір цифр болуы керек")
        return value

    @field_validator("full_name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = " ".join(value.split())
        if len(value) < 2:
            raise ValueError("аты-жөні тым қысқа")
        return value


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    role: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
