from tests.conftest import create_product


def test_cart_requires_auth(client):
    assert client.get("/cart").status_code == 401


def test_add_and_list_cart(client, admin_headers, user_headers):
    product = create_product(client, admin_headers, price="250.00")

    resp = client.post(
        "/cart",
        json={"product_id": product["id"], "quantity": 2},
        headers=user_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["quantity"] == 2

    cart = client.get("/cart", headers=user_headers).json()
    assert cart["total"] == 1
    assert cart["total_cost"] == "500.00"


def test_add_same_product_increments(client, admin_headers, user_headers):
    product = create_product(client, admin_headers)
    client.post("/cart", json={"product_id": product["id"], "quantity": 1}, headers=user_headers)
    resp = client.post("/cart", json={"product_id": product["id"], "quantity": 3}, headers=user_headers)
    assert resp.json()["quantity"] == 4


def test_add_missing_product(client, user_headers):
    resp = client.post(
        "/cart", json={"product_id": 999, "quantity": 1}, headers=user_headers
    )
    assert resp.status_code == 404


def test_update_cart_quantity(client, admin_headers, user_headers):
    product = create_product(client, admin_headers)
    item = client.post(
        "/cart", json={"product_id": product["id"], "quantity": 1}, headers=user_headers
    ).json()

    resp = client.patch(
        f"/cart/{item['id']}", json={"quantity": 7}, headers=user_headers
    )
    assert resp.status_code == 200
    assert resp.json()["quantity"] == 7


def test_delete_cart_item(client, admin_headers, user_headers):
    product = create_product(client, admin_headers)
    item = client.post(
        "/cart", json={"product_id": product["id"], "quantity": 1}, headers=user_headers
    ).json()

    assert client.delete(f"/cart/{item['id']}", headers=user_headers).status_code == 204
    assert client.get("/cart", headers=user_headers).json()["total"] == 0


def test_cart_is_isolated_per_user(client, admin_headers, user_headers):
    product = create_product(client, admin_headers)
    item = client.post(
        "/cart", json={"product_id": product["id"], "quantity": 1}, headers=user_headers
    ).json()
    # admin пытается изменить чужую позицию
    resp = client.patch(
        f"/cart/{item['id']}", json={"quantity": 99}, headers=admin_headers
    )
    assert resp.status_code == 404
