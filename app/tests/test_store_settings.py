URL = "/api/v1/settings/theme"


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_theme_is_null_until_set(client):
    response = client.get(URL)
    assert response.status_code == 200
    assert response.json() == {"theme": None}


def test_admin_theme_is_visible_to_everyone(client, admin_token):
    for theme in ("ocean", "forest"):
        response = client.put(URL, json={"theme": theme}, headers=auth(admin_token))
        assert response.status_code == 200
        assert client.get(URL).json() == {"theme": theme}


def test_customer_cannot_set_theme(client, user_token):
    response = client.put(URL, json={"theme": "ocean"}, headers=auth(user_token))
    assert response.status_code == 403
    assert client.get(URL).json() == {"theme": None}


def test_anonymous_cannot_set_theme(client):
    assert client.put(URL, json={"theme": "ocean"}).status_code == 401


def test_invalid_theme_id_is_rejected(client, admin_token):
    response = client.put(URL, json={"theme": "Bad Theme!"}, headers=auth(admin_token))
    assert response.status_code == 422
