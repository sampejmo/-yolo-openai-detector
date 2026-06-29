import os
from unittest.mock import MagicMock

os.environ.setdefault("API_KEY", "test-secret-key")

import pytest
from fastapi.testclient import TestClient

from pers.config import Settings
from pers.main import create_app
from pers.services.detector import DetectorService
from tests.fakes import FakeResult


@pytest.fixture
def settings() -> Settings:
    return Settings(api_key="test-secret-key", model_id="yolo-detect-nano")


@pytest.fixture
def mock_detector(settings: Settings) -> DetectorService:
    model = MagicMock()
    model.predict.return_value = [FakeResult()]
    detector = DetectorService(settings, model=model)
    detector._loaded = True
    return detector


@pytest.fixture
def client(settings: Settings, mock_detector: DetectorService) -> TestClient:
    return TestClient(create_app(settings, detector=mock_detector))


@pytest.fixture
def auth_headers() -> dict[str, str]:
    return {"Authorization": "Bearer test-secret-key"}
