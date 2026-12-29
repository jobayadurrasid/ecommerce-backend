import uuid

import pytest

from app.core.config import settings


@pytest.fixture(autouse=True)
def demo_mode(monkeypatch):
    monkeypatch.setattr(settings, "PAYMENT_DEMO_MODE", True)
    monkeypatch.setattr(settings, "PUBLIC_BASE_URL", "http://testserver")
    for key in ("STRIPE_SECRET_KEY", "BKASH_APP_KEY", "BKASH_APP_SECRET"):
        monkeypatch.setattr(settings, key, "")


@pytest.fixture
def auth(user_token):
    return {"Authorization": f"Bearer {user_token}"}


def checkout(client, auth, catalog, provider, return_url=None):
    order = client.post(
        "/api/v1/orders/",
        json={
            "items": [{"product_id": str(catalog["product"].id), "quantity": 2}],
            "shipping_address": "Demo St",
        },
        headers=auth,
    ).json()
    res = client.post(
        "/api/v1/payments/checkout",
        json={"order_id": order["id"], "provider": provider, "currency": "BDT", "return_url": return_url},
        headers=auth,
    )
    assert res.status_code == 201
    return res.json()


def order_status(client, auth, data):
    return client.get(f"/api/v1/orders/{data['order_id']}", headers=auth).json()["status"]


def stock(client, catalog):
    return client.get(f"/api/v1/products/{catalog['product'].id}").json()["stock"]


@pytest.mark.parametrize("provider", ["stripe", "bkash"])
def test_demo_success(client, auth, test_catalog, provider):
    data = checkout(client, auth, test_catalog, provider, "https://shop.test/done?lang=bn")
    page = client.get(data["checkout_url"])
    assert page.status_code == 200
    assert "Demo only" in page.text

    for _ in range(2):  # a repeated submit must not take stock twice
        res = client.post(f"{data['checkout_url']}/success", follow_redirects=False)
        assert res.status_code == 303
        assert res.headers["location"] == (
            f"https://shop.test/done?lang=bn&payment_id={data['payment_id']}&status=successful"
        )
    assert order_status(client, auth, data) == "paid"
    assert stock(client, test_catalog) == 8


@pytest.mark.parametrize("outcome", ["fail", "cancel"])
def test_demo_failure_stays_failed(client, auth, test_catalog, outcome):
    data = checkout(client, auth, test_catalog, "bkash")
    res = client.post(f"{data['checkout_url']}/{outcome}")
    assert "failed" in res.text

    executed = client.post(
        "/api/v1/payments/execute",
        json={"payment_id": data["payment_id"], "payment_id_bkash": "x"},
        headers=auth,
    )
    assert executed.json()["status"] == "failed"
    assert order_status(client, auth, data) == "pending"
    assert stock(client, test_catalog) == 10


def test_unsafe_return_url_is_ignored(client, auth, test_catalog):
    data = checkout(client, auth, test_catalog, "stripe", "javascript:alert(1)")
    res = client.post(f"{data['checkout_url']}/success", follow_redirects=False)
    assert res.headers["location"] == f"/api/v1/payments/demo/{data['payment_id']}"


@pytest.mark.parametrize("setting,value", [("PAYMENT_DEMO_MODE", False), ("STRIPE_SECRET_KEY", "sk_test_x")])
def test_demo_unavailable_when_off_or_keys_set(client, auth, test_catalog, monkeypatch, setting, value):
    data = checkout(client, auth, test_catalog, "stripe")
    monkeypatch.setattr(settings, setting, value)
    assert client.get(data["checkout_url"]).status_code == 404
    assert client.post(f"{data['checkout_url']}/success").status_code == 404
    assert order_status(client, auth, data) == "pending"


def test_unknown_demo_payment(client):
    assert client.get(f"/api/v1/payments/demo/{uuid.uuid4()}").status_code == 404
