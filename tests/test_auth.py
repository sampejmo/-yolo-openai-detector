from pers.auth import extract_bearer_token, openai_auth_error


def test_extract_bearer_token_valid() -> None:
    assert extract_bearer_token("Bearer abc123") == "abc123"


def test_extract_bearer_token_missing() -> None:
    assert extract_bearer_token(None) is None
    assert extract_bearer_token("Token abc123") is None
    assert extract_bearer_token("Bearer ") is None


def test_openai_auth_error_shape() -> None:
    response = openai_auth_error()
    assert response.status_code == 401
    body = response.body.decode()
    assert "invalid_api_key" in body
