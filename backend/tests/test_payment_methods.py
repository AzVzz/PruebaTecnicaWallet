SAMPLE = {
    "type": "card",
    "alias": "Mi tarjeta",
    "institution": "BBVA",
    "currency": "mxn",
    "identifier": "4111111111111234",
}


def test_create_masks_and_uppercases(auth_client):
    resp = auth_client.post("/api/payment-methods", json=SAMPLE)
    assert resp.status_code == 201
    body = resp.json()
    assert body["identifier_masked"].endswith("1234")
    assert body["identifier_masked"].startswith("*")
    assert body["currency"] == "MXN"
    # El identificador en texto plano nunca se devuelve.
    assert "identifier" not in body
    assert "4111111111111234" not in str(body)


def test_prevent_duplicates(auth_client):
    assert auth_client.post("/api/payment-methods", json=SAMPLE).status_code == 201
    dup = auth_client.post("/api/payment-methods", json=SAMPLE)
    assert dup.status_code == 409


def test_list_and_pagination(auth_client):
    for i in range(3):
        auth_client.post(
            "/api/payment-methods",
            json={**SAMPLE, "identifier": f"40000000000000{i:02d}", "alias": f"PM {i}"},
        )
    resp = auth_client.get("/api/payment-methods", params={"page": 1, "page_size": 2})
    body = resp.json()
    assert body["total"] == 3
    assert len(body["items"]) == 2


def test_deactivate_and_filter(auth_client):
    pm_id = auth_client.post("/api/payment-methods", json=SAMPLE).json()["id"]
    upd = auth_client.patch(f"/api/payment-methods/{pm_id}/status", json={"status": "inactive"})
    assert upd.status_code == 200
    assert upd.json()["status"] == "inactive"

    active = auth_client.get("/api/payment-methods", params={"status": "active"})
    assert active.json()["total"] == 0


def test_soft_delete_hides_method(auth_client):
    pm_id = auth_client.post("/api/payment-methods", json=SAMPLE).json()["id"]
    assert auth_client.delete(f"/api/payment-methods/{pm_id}").status_code == 204
    assert auth_client.get(f"/api/payment-methods/{pm_id}").status_code == 404
    assert auth_client.get("/api/payment-methods").json()["total"] == 0


def test_can_readd_after_soft_delete(auth_client):
    pm_id = auth_client.post("/api/payment-methods", json=SAMPLE).json()["id"]
    assert auth_client.delete(f"/api/payment-methods/{pm_id}").status_code == 204
    # El mismo identificador debe poder registrarse de nuevo una vez eliminado el anterior.
    again = auth_client.post("/api/payment-methods", json=SAMPLE)
    assert again.status_code == 201


def test_cannot_access_others_methods(client):
    client.post(
        "/api/auth/register",
        json={"email": "owner@test.com", "full_name": "Owner", "password": "password123"},
    )
    pm_id = client.post("/api/payment-methods", json=SAMPLE).json()["id"]
    client.post("/api/auth/logout")
    client.cookies.clear()

    client.post(
        "/api/auth/register",
        json={"email": "intruder@test.com", "full_name": "Intruder", "password": "password123"},
    )
    assert client.get(f"/api/payment-methods/{pm_id}").status_code == 404


def test_payment_methods_require_auth(client):
    assert client.get("/api/payment-methods").status_code == 401
