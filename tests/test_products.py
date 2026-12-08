from tests.conftest import create_category, create_product


def test_create_product_requires_admin(client, user_headers):
    resp = client.post(
        "/products",
        json={"name": "X", "price": "10.00"},
        headers=user_headers,
    )
    assert resp.status_code == 403


def test_create_and_get_product(client, admin_headers):
    category = create_category(client, admin_headers)
    product = create_product(client, admin_headers, category_id=category["id"])
    assert product["name"] == "Телефон"

    resp = client.get(f"/products/{product['id']}")
    assert resp.status_code == 200
    assert resp.json()["category_id"] == category["id"]


def test_get_missing_product(client):
    assert client.get("/products/999").status_code == 404


def test_list_products_pagination(client, admin_headers):
    for i in range(5):
        create_product(client, admin_headers, name=f"Товар {i}")
    resp = client.get("/products", params={"limit": 2, "offset": 0})
    body = resp.json()
    assert body["total"] == 5
    assert len(body["items"]) == 2
    assert body["limit"] == 2


def test_list_products_filters(client, admin_headers):
    cat_a = create_category(client, admin_headers, "A")
    cat_b = create_category(client, admin_headers, "B")
    create_product(client, admin_headers, name="Дешёвый", price="100.00", rating="3.0", category_id=cat_a["id"])
    create_product(client, admin_headers, name="Дорогой", price="5000.00", rating="4.8", category_id=cat_b["id"])

    by_category = client.get("/products", params={"category_id": cat_a["id"]}).json()
    assert by_category["total"] == 1
    assert by_category["items"][0]["name"] == "Дешёвый"

    by_price = client.get("/products", params={"min_price": "1000", "max_price": "9999"}).json()
    assert by_price["total"] == 1
    assert by_price["items"][0]["name"] == "Дорогой"

    by_rating = client.get("/products", params={"min_rating": "4.5"}).json()
    assert by_rating["total"] == 1
    assert by_rating["items"][0]["name"] == "Дорогой"


def test_update_product(client, admin_headers):
    product = create_product(client, admin_headers)
    resp = client.patch(
        f"/products/{product['id']}",
        json={"price": "1500.00"},
        headers=admin_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["price"] == "1500.00"
    assert resp.json()["name"] == "Телефон"


def test_delete_product(client, admin_headers):
    product = create_product(client, admin_headers)
    resp = client.delete(f"/products/{product['id']}", headers=admin_headers)
    assert resp.status_code == 204
    assert client.get(f"/products/{product['id']}").status_code == 404


def test_create_product_invalid_category(client, admin_headers):
    resp = client.post(
        "/products",
        json={"name": "X", "price": "10.00", "category_id": 999},
        headers=admin_headers,
    )
    assert resp.status_code == 400
