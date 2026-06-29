from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from PIL import Image

from pers.config import Settings
from pers.services.detector import DetectorService


class FakeBox:
    def __init__(self, class_id: int, confidence: float, xyxy: list[float]) -> None:
        self.cls = SimpleNamespace(item=lambda: class_id)
        self.conf = SimpleNamespace(item=lambda: confidence)
        self.xyxy = [SimpleNamespace(tolist=lambda: xyxy)]


class FakeResult:
    def __init__(self) -> None:
        self.names = {0: "person", 1: "bicycle"}
        self.boxes = [
            FakeBox(0, 0.91, [10.0, 20.0, 100.0, 200.0]),
            FakeBox(1, 0.75, [150.0, 50.0, 220.0, 180.0]),
        ]


@pytest.fixture
def settings() -> Settings:
    return Settings(api_key="test-key")


@pytest.fixture
def mock_model() -> MagicMock:
    model = MagicMock()
    model.predict.return_value = [FakeResult()]
    return model


@pytest.fixture
def detector(settings: Settings, mock_model: MagicMock) -> DetectorService:
    service = DetectorService(settings, model=mock_model)
    service._loaded = True
    return service


def test_predict_returns_detections(detector: DetectorService, mock_model: MagicMock) -> None:
    image = Image.new("RGB", (640, 480), color="white")
    result = detector.predict(image)

    assert result.image_size.width == 640
    assert result.image_size.height == 480
    assert result.inference_ms >= 0
    assert len(result.detections) == 2
    assert result.detections[0].class_name == "person"
    assert result.detections[0].confidence == pytest.approx(0.91)
    assert result.detections[0].bbox.as_list() == [10.0, 20.0, 100.0, 200.0]

    mock_model.predict.assert_called_once_with(
        source=image,
        conf=detector._settings.confidence_threshold,
        iou=detector._settings.iou_threshold,
        device="cpu",
        verbose=False,
    )


def test_predict_requires_loaded_model(settings: Settings) -> None:
    detector = DetectorService(settings)
    with pytest.raises(RuntimeError, match="not loaded"):
        detector.predict(Image.new("RGB", (10, 10)))


def test_predict_empty_boxes(settings: Settings, mock_model: MagicMock) -> None:
    empty_result = SimpleNamespace(names={}, boxes=None)
    mock_model.predict.return_value = [empty_result]
    detector = DetectorService(settings, model=mock_model)
    detector._loaded = True

    result = detector.predict(Image.new("RGB", (32, 32)))
    assert result.detections == []
