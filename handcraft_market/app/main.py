"""«Шебер Базар» — қолөнер бұйымдарын сатуға арналған маркетплейс.

FastAPI қосымшасын құру, роутерлерді қосу және қателерді өңдеу.
"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app.routers import auth, cart, catalog, orders, pages, products, wishlist

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Шебер Базар API",
    description="Қолөнер бұйымдарын сатуға арналған маркетплейстің REST API құжаттамасы",
    version="1.0.0",
)


def kk_message(err: dict) -> str:
    """Pydantic қатесінің түріне қарай қазақша түсіндірме қайтарады."""
    ctx = err.get("ctx") or {}
    templates = {
        "missing": "міндетті өріс толтырылмаған",
        "string_too_short": "кемінде {min_length} таңба болуы керек",
        "string_too_long": "{max_length} таңбадан аспауы керек",
        "string_pattern_mismatch": "мәннің форматы сәйкес емес",
        "greater_than": "мәні {gt}-ден үлкен болуы керек",
        "greater_than_equal": "мәні {ge}-ден кем болмауы керек",
        "less_than_equal": "мәні {le}-ден аспауы керек",
        "int_parsing": "бүтін сан болуы керек",
        "decimal_parsing": "сан болуы керек",
        "literal_error": "рұқсат етілген мәндердің бірі болуы керек: {expected}",
        "json_invalid": "JSON құрылымы қате",
    }
    if err["type"] == "value_error":
        text = str(ctx.get("error", err["msg"]))
        return "email мекенжайының форматы қате" if "email" in text.lower() else text
    template = templates.get(err["type"])
    return template.format(**ctx) if template else err["msg"]


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    """422 жауабын түсінікті етіп қайтару: қай өріс және неге қате."""
    errors = [{
        "field": ".".join(str(x) for x in err["loc"] if x != "body"),
        "message": kk_message(err),
        "type": err["type"],
    } for err in exc.errors()]
    return JSONResponse(status_code=422, content={
        "detail": "Деректер валидациядан өтпеді",
        "errors": errors,
    })


app.mount("/static", StaticFiles(directory="app/static"), name="static")
for module in (auth, catalog, products, cart, orders, wishlist, pages):
    app.include_router(module.router)
