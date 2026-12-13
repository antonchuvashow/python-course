"""End-to-End тест: сквозной сценарий покупки.

Проверяет полный путь через HTTP API:
регистрация -> вход -> (админ) создаёт категорию, товар и акцию ->
покупатель смотрит каталог, оставляет отзыв, наполняет корзину,
меняет количество и проверяет итоговую стоимость.
"""
from conftest import auth_header, login, register_user


async def test_full_shopping_flow(client, admin_headers):
    # 1. Покупатель регистрируется и входит.
    await register_user(client, "buyer", "buyerpass")
    tokens = await login(client, "buyer", "buyerpass")
    buyer = auth_header(tokens["access_token"])

    # 2. Администратор наполняет каталог: категория + два товара.
    category = (
        await client.post(
            "/categories", json={"name": "Телефоны"}, headers=admin_headers
        )
    ).json()
    phone = (
        await client.post(
            "/products",
            json={
                "name": "Смартфон",
                "description": "Флагман",
                "price": "1500.00",
                "rating": "4.7",
                "category_id": category["id"],
            },
            headers=admin_headers,
        )
    ).json()
    case = (
        await client.post(
            "/products",
            json={
                "name": "Чехол",
                "price": "300.00",
                "rating": "4.0",
                "category_id": category["id"],
            },
            headers=admin_headers,
        )
    ).json()

    # 3. Администратор публикует рекламную акцию, покупатель видит её.
    await client.post(
        "/promotions",
        json={"title": "Распродажа", "is_active": True},
        headers=admin_headers,
    )
    promos = (await client.get("/promotions", params={"is_active": True})).json()
    assert promos["total"] == 1

    # 4. Покупатель смотрит каталог с фильтром по категории.
    catalog = (
        await client.get("/products", params={"category_id": category["id"]})
    ).json()
    assert catalog["total"] == 2

    # 5. Покупатель оставляет отзыв к товару.
    review = await client.post(
        f"/products/{phone['id']}/reviews",
        json={"text": "Очень доволен"},
        headers=buyer,
    )
    assert review.status_code == 201
    reviews = (await client.get(f"/products/{phone['id']}/reviews")).json()
    assert reviews["total"] == 1

    # 6. Покупатель наполняет корзину.
    await client.post(
        "/cart", json={"product_id": phone["id"], "quantity": 1}, headers=buyer
    )
    case_item = (
        await client.post(
            "/cart", json={"product_id": case["id"], "quantity": 2}, headers=buyer
        )
    ).json()

    cart = (await client.get("/cart", headers=buyer)).json()
    assert cart["total"] == 2
    # 1*1500 + 2*300 = 2100
    assert cart["total_cost"] == "2100.00"

    # 7. Покупатель меняет количество чехлов и проверяет пересчёт стоимости.
    await client.patch(
        f"/cart/{case_item['id']}", json={"quantity": 1}, headers=buyer
    )
    cart = (await client.get("/cart", headers=buyer)).json()
    # 1*1500 + 1*300 = 1800
    assert cart["total_cost"] == "1800.00"

    # 8. Покупатель удаляет товар из корзины.
    await client.delete(f"/cart/{case_item['id']}", headers=buyer)
    cart = (await client.get("/cart", headers=buyer)).json()
    assert cart["total"] == 1
    assert cart["total_cost"] == "1500.00"
