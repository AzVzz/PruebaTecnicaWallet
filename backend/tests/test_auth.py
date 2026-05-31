def test_register_and_me(client):
    resp = client.post(
        "/api/auth/register",
        json={"email": "a@test.com", "full_name": "Alice", "password": "password123"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["user"]["email"] == "a@test.com"
    assert "hashed_password" not in body["user"]

    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == "a@test.com"


def test_register_duplicate_email(client):
    payload = {"email": "dup@test.com", "full_name": "Dup", "password": "password123"}
    assert client.post("/api/auth/register", json=payload).status_code == 201
    second = client.post("/api/auth/register", json=payload)
    assert second.status_code == 409


def test_login_wrong_password(client):
    client.post(
        "/api/auth/register",
        json={"email": "b@test.com", "full_name": "Bob", "password": "password123"},
    )
    resp = client.post("/api/auth/login", json={"email": "b@test.com", "password": "wrong"})
    assert resp.status_code == 401


def test_me_requires_auth(client):
    assert client.get("/api/auth/me").status_code == 401


def test_logout_clears_session(auth_client):
    assert auth_client.post("/api/auth/logout").status_code == 204
    auth_client.cookies.clear()
    assert auth_client.get("/api/auth/me").status_code == 401
