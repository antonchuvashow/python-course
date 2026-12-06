from fastapi import FastAPI

from app.routers import auth, cart, categories, products, promotions

app = FastAPI(title="Интернет-магазин API")

app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(promotions.router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
