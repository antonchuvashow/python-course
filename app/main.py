"""Точка входа приложения: создание FastAPI и подключение маршрутов."""
from fastapi import FastAPI

from app.api.routers import auth, cart, categories, products, promotions

app = FastAPI(title="Интернет-магазин API")

# Подключаем маршруты по доменам.
app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(promotions.router)


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    """Простой healthcheck для проверки, что сервис поднят."""
    return {"status": "ok"}
