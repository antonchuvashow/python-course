"""Тесты корзины: добавление, изменение количества, стоимость, изоляция."""
from conftest import create_product


async def test_cart_requires_auth(client):
    resp = await client.get("/cart")
    assert resp.status_code == 401


async def test_add_and_list_cart(client, admin_headers, user_headers):
    product = await create_product(client, admin_headers, price="250.00")

    resp = await client.post(
        "/cart",
        json={"product_id": product["id"], "quantity": 2},
        headers=user_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["quantity"] == 2

    cart = (await client.get("/cart", headers=user_headers)).json()
    assert cart["total"] == 1
    assert cart["total_cost"] == "500.00"


async def test_add_same_product_increments(client, admin_headers, user_headers):
    product = await create_product(client, admin_headers)
    await client.post(
        "/cart", json={"product_id": product["id"], "quantity": 1}, headers=user_headers
    )
    resp = await client.post(
        "/cart", json={"product_id": product["id"], "quantity": 3}, headers=user_headers
    )
    assert resp.json()["quantity"] == 4


async def test_add_missing_product(client, user_headers):
    resp = await client.post(
        "/cart", json={"product_id": 999, "quantity": 1}, headers=user_headers
    )
    assert resp.status_code == 404


async def test_update_cart_quantity(client, admin_headers, user_headers):
    product = await create_product(client, admin_headers)
    item = (
        await client.post(
            "/cart", json={"product_id": product["id"], "quantity": 1}, headers=user_headers
        )
    ).json()

    resp = await client.patch(
        f"/cart/{item['id']}", json={"quantity": 7}, headers=user_headers
    )
    assert resp.status_code == 200
    assert resp.json()["quantity"] == 7


async def test_delete_cart_item(client, admin_headers, user_headers):
    product = await create_product(client, admin_headers)
    item = (
        await client.post(
            "/cart", json={"product_id": product["id"], "quantity": 1}, headers=user_headers
        )
    ).json()

    deleted = await client.delete(f"/cart/{item['id']}", headers=user_headers)
    assert deleted.status_code == 204
    cart = (await client.get("/cart", headers=user_headers)).json()
    assert cart["total"] == 0


async def test_cart_is_isolated_per_user(client, admin_headers, user_headers):
    product = await create_product(client, admin_headers)
    item = (
        await client.post(
            "/cart", json={"product_id": product["id"], "quantity": 1}, headers=user_headers
        )
    ).json()
    # Админ не может изменить чужую позицию корзины.
    resp = await client.patch(
        f"/cart/{item['id']}", json={"quantity": 99}, headers=admin_headers
    )
    assert resp.status_code == 404
