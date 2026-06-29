def test_health_no_auth_required(client) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_models_requires_auth(client) -> None:
    response = client.get("/v1/models")
    assert response.status_code == 401
    body = response.json()
    assert body["error"]["code"] == "missing_api_key"


def test_models_wrong_key(client) -> None:
    response = client.get("/v1/models", headers={"Authorization": "Bearer wrong-key"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_api_key"


def test_models_list(client, auth_headers) -> None:
    response = client.get("/v1/models", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["object"] == "list"
    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == "yolo-detect-nano"
    assert body["data"][0]["object"] == "model"
    assert body["data"][0]["owned_by"] == "pers"


def test_models_get(client, auth_headers) -> None:
    response = client.get("/v1/models/yolo-detect-nano", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == "yolo-detect-nano"


def test_models_get_not_found(client, auth_headers) -> None:
    response = client.get("/v1/models/unknown-model", headers=auth_headers)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "model_not_found"
