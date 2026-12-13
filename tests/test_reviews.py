"""Тесты отзывов о товарах."""
from conftest import create_product


async def test_create_review_requires_auth(client, admin_headers):
    product = await create_product(client, admin_headers)
    resp = await client.post(
        f"/products/{product['id']}/reviews", json={"text": "Отлично"}
    )
    assert resp.status_code == 401


async def test_create_and_list_reviews(client, admin_headers, user_headers):
    product = await create_product(client, admin_headers)

    resp = await client.post(
        f"/products/{product['id']}/reviews",
        json={"text": "Отличный товар"},
        headers=user_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["text"] == "Отличный товар"

    listing = (await client.get(f"/products/{product['id']}/reviews")).json()
    assert listing["total"] == 1
    assert listing["items"][0]["product_id"] == product["id"]


async def test_review_on_missing_product(client, user_headers):
    resp = await client.post(
        "/products/999/reviews", json={"text": "Нет товара"}, headers=user_headers
    )
    assert resp.status_code == 404
