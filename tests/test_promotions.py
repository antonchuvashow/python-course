"""Тесты рекламных акций: CRUD, фильтр активности, права доступа."""


async def _create_promotion(client, headers, **overrides):
    payload = {"title": "Скидка 20%", "description": "На всё", "is_active": True}
    payload.update(overrides)
    return await client.post("/promotions", json=payload, headers=headers)


async def test_create_promotion_requires_admin(client, user_headers):
    resp = await _create_promotion(client, user_headers)
    assert resp.status_code == 403


async def test_create_and_list_promotions(client, admin_headers):
    created = await _create_promotion(client, admin_headers)
    assert created.status_code == 201

    resp = await client.get("/promotions")
    assert resp.status_code == 200
    assert resp.json()["total"] == 1


async def test_filter_active_promotions(client, admin_headers):
    await _create_promotion(client, admin_headers, title="Активная", is_active=True)
    await _create_promotion(client, admin_headers, title="Завершённая", is_active=False)

    active = (await client.get("/promotions", params={"is_active": True})).json()
    assert active["total"] == 1
    assert active["items"][0]["title"] == "Активная"


async def test_update_promotion(client, admin_headers):
    promo = (await _create_promotion(client, admin_headers)).json()
    resp = await client.patch(
        f"/promotions/{promo['id']}",
        json={"is_active": False},
        headers=admin_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["is_active"] is False


async def test_delete_promotion(client, admin_headers):
    promo = (await _create_promotion(client, admin_headers)).json()
    deleted = await client.delete(
        f"/promotions/{promo['id']}", headers=admin_headers
    )
    assert deleted.status_code == 204
    missing = await client.get(f"/promotions/{promo['id']}")
    assert missing.status_code == 404
