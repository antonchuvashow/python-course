def _create_promotion(client, admin_headers, **overrides):
    payload = {"title": "Скидка 20%", "description": "На всё", "is_active": True}
    payload.update(overrides)
    return client.post("/promotions", json=payload, headers=admin_headers)


def test_create_promotion_requires_admin(client, user_headers):
    resp = _create_promotion(client, user_headers)
    assert resp.status_code == 403


def test_create_and_list_promotions(client, admin_headers):
    assert _create_promotion(client, admin_headers).status_code == 201

    resp = client.get("/promotions")
    assert resp.status_code == 200
    assert resp.json()["total"] == 1


def test_filter_active_promotions(client, admin_headers):
    _create_promotion(client, admin_headers, title="Активная", is_active=True)
    _create_promotion(client, admin_headers, title="Завершённая", is_active=False)

    active = client.get("/promotions", params={"is_active": True}).json()
    assert active["total"] == 1
    assert active["items"][0]["title"] == "Активная"


def test_update_promotion(client, admin_headers):
    promo = _create_promotion(client, admin_headers).json()
    resp = client.patch(
        f"/promotions/{promo['id']}",
        json={"is_active": False},
        headers=admin_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["is_active"] is False


def test_delete_promotion(client, admin_headers):
    promo = _create_promotion(client, admin_headers).json()
    assert client.delete(
        f"/promotions/{promo['id']}", headers=admin_headers
    ).status_code == 204
    assert client.get(f"/promotions/{promo['id']}").status_code == 404
