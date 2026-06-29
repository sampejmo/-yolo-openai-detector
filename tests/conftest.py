import os

os.environ.setdefault("API_KEY", "test-secret-key")

import pytest
from fastapi.testclient import TestClient

from pers.config import Settings
from pers.main import create_app


@pytest.fixture
def settings() -> Settings:
    return Settings(api_key="test-secret-key", model_id="yolo-detect-nano")


@pytest.fixture
def client(settings: Settings) -> TestClient:
    return TestClient(create_app(settings))


@pytest.fixture
def auth_headers() -> dict[str, str]:
    return {"Authorization": "Bearer test-secret-key"}
