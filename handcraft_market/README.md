# Шебер Базар — қолөнер бұйымдарын сатуға арналған маркетплейс

«Веб бағдарламалау» пәні бойынша курстық жұмыс (17-нұсқа). FastAPI + Pydantic + SQLAlchemy + Jinja2 + JWT.

## Іске қосу

```bash
python -m venv venv
venv\Scripts\activate            # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python seed.py                   # демо-деректерді жүктеу (дерекқорды қайта құрады)
uvicorn app.main:app --reload
```

Сайт: http://127.0.0.1:8000 · Swagger UI: http://127.0.0.1:8000/docs · ReDoc: http://127.0.0.1:8000/redoc

## Демо-аккаунттар

| Рөл | Email | Құпиясөз |
|-----|-------|----------|
| Әкімші | admin@sheberbazar.kz | Admin2026 |
| Сатып алушы | aliya@mail.kz | Aliya2026 |
| Сатып алушы | daniyar@mail.kz | Daniyar2026 |

## Тесттер

```bash
pip install pytest httpx
python -m pytest -q tests
```

## Баптаулар

- `DATABASE_URL` — дерекқор (әдепкі `sqlite:///./shop.db`, PostgreSQL: `postgresql+psycopg://user:pass@host/db`)
- `SECRET_KEY` — JWT қолтаңбасының кілті (өндірісте міндетті түрде өзгертіңіз)
