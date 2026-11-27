"""Негізгі пайдаланушылық сценарийлердің автоматты тесттері (pytest)."""
import os

os.environ["DATABASE_URL"] = "sqlite:///./test_shop.db"

import pytest
from fastapi.testclient import TestClient

import seed  # noqa: F401  — тест дерекқорын демо-деректермен толтырады
from app.main import app

client = TestClient(app)


def token(email, password):
    r = client.post("/api/auth/token", data={"username": email, "password": password})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_catalog_pagination_and_filters():
    r = client.get("/api/products", params={"size": 5, "page": 2})
    assert r.status_code == 200 and r.json()["page"] == 2 and len(r.json()["items"]) == 5
    r = client.get("/api/products", params={"min_price": 10000, "max_price": 30000, "sort": "price_asc"})
    prices = [float(p["price"]) for p in r.json()["items"]]
    assert prices == sorted(prices) and all(10000 <= p <= 30000 for p in prices)
    assert client.get("/api/products", params={"q": "кесе"}).json()["total"] == 1


def test_product_detail_and_404():
    assert client.get("/api/products/1").json()["rating"] == 4.5
    assert client.get("/api/products/999").status_code == 404


def test_register_validation_422():
    r = client.post("/api/auth/register", json={"email": "bad-email", "full_name": "А", "password": "12345"})
    assert r.status_code == 422
    fields = {e["field"] for e in r.json()["errors"]}
    assert {"email", "full_name", "password"} <= fields


def test_register_login_cart_order_flow():
    r = client.post("/api/auth/register", json={"email": "test@mail.kz", "full_name": "Тест Қолданушы", "password": "Test2026"})
    assert r.status_code == 201 and r.json()["role"] == "buyer"
    h = token("test@mail.kz", "Test2026")
    assert client.post("/api/cart/items", json={"product_id": 5, "quantity": 2}, headers=h).status_code == 201
    assert client.patch("/api/cart/items/5", json={"quantity": 3}, headers=h).json()["count"] == 3
    r = client.post("/api/orders", json={"address": "Көкшетау қ., Абай к-сі, 76", "phone": "+77011234567"}, headers=h)
    assert r.status_code == 201 and float(r.json()["total"]) == 13500
    assert len(client.get("/api/orders/my", headers=h).json()) == 1
    assert client.get("/api/cart", headers=h).json()["count"] == 0


def test_roles():
    buyer = token("aliya@mail.kz", "Aliya2026")
    admin = token("admin@sheberbazar.kz", "Admin2026")
    new = {"title": "Тексеру бұйымы", "description": "Тест үшін жасалған бұйым", "material": "ағаш",
           "price": "1000", "stock": 1, "category_id": 3, "master_id": 3}
    assert client.post("/api/products", json=new).status_code == 401
    assert client.post("/api/products", json=new, headers=buyer).status_code == 403
    r = client.post("/api/products", json=new, headers=admin)
    assert r.status_code == 201
    assert client.delete(f"/api/products/{r.json()['id']}", headers=admin).status_code == 204
