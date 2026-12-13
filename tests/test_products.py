"""Тесты каталога товаров: CRUD, фильтры, пагинация, права доступа."""
from conftest import create_category, create_product


async def test_create_product_requires_admin(client, user_headers):
    resp = await client.post(
        "/products",
        json={"name": "X", "price": "10.00"},
        headers=user_headers,
    )
    assert resp.status_code == 403


async def test_create_and_get_product(client, admin_headers):
    category = await create_category(client, admin_headers)
    product = await create_product(client, admin_headers, category_id=category["id"])
    assert product["name"] == "Телефон"

    resp = await client.get(f"/products/{product['id']}")
    assert resp.status_code == 200
    assert resp.json()["category_id"] == category["id"]


async def test_get_missing_product(client):
    resp = await client.get("/products/999")
    assert resp.status_code == 404


async def test_list_products_pagination(client, admin_headers):
    for i in range(5):
        await create_product(client, admin_headers, name=f"Товар {i}")
    resp = await client.get("/products", params={"limit": 2, "offset": 0})
    body = resp.json()
    assert body["total"] == 5
    assert len(body["items"]) == 2
    assert body["limit"] == 2


async def test_list_products_filters(client, admin_headers):
    cat_a = await create_category(client, admin_headers, "A")
    cat_b = await create_category(client, admin_headers, "B")
    await create_product(
        client, admin_headers, name="Дешёвый", price="100.00", rating="3.0", category_id=cat_a["id"]
    )
    await create_product(
        client, admin_headers, name="Дорогой", price="5000.00", rating="4.8", category_id=cat_b["id"]
    )

    by_category = (await client.get("/products", params={"category_id": cat_a["id"]})).json()
    assert by_category["total"] == 1
    assert by_category["items"][0]["name"] == "Дешёвый"

    by_price = (await client.get("/products", params={"min_price": "1000", "max_price": "9999"})).json()
    assert by_price["total"] == 1
    assert by_price["items"][0]["name"] == "Дорогой"

    by_rating = (await client.get("/products", params={"min_rating": "4.5"})).json()
    assert by_rating["total"] == 1
    assert by_rating["items"][0]["name"] == "Дорогой"


async def test_update_product(client, admin_headers):
    product = await create_product(client, admin_headers)
    resp = await client.patch(
        f"/products/{product['id']}",
        json={"price": "1500.00"},
        headers=admin_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["price"] == "1500.00"
    assert resp.json()["name"] == "Телефон"


async def test_delete_product(client, admin_headers):
    product = await create_product(client, admin_headers)
    resp = await client.delete(f"/products/{product['id']}", headers=admin_headers)
    assert resp.status_code == 204
    missing = await client.get(f"/products/{product['id']}")
    assert missing.status_code == 404


async def test_create_product_invalid_category(client, admin_headers):
    resp = await client.post(
        "/products",
        json={"name": "X", "price": "10.00", "category_id": 999},
        headers=admin_headers,
    )
    assert resp.status_code == 400


async def test_create_product_invalid_price(client, admin_headers):
    # Отрицательная цена отклоняется валидацией.
    resp = await client.post(
        "/products",
        json={"name": "X", "price": "-5.00"},
        headers=admin_headers,
    )
    assert resp.status_code == 422
