import time
from typing import Protocol

from PIL import Image

from pers.config import Settings
from pers.schemas.detection import BoundingBox, Detection, DetectionResponse, ImageSize


class YOLOModel(Protocol):
    def predict(
        self,
        source: Image.Image,
        conf: float,
        iou: float,
        device: str,
        verbose: bool,
    ): ...


class DetectorService:
    def __init__(self, settings: Settings, model: YOLOModel | None = None) -> None:
        self._settings = settings
        self._model = model
        self._loaded = model is not None

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def load(self) -> None:
        if self._loaded:
            return
        from ultralytics import YOLO

        self._model = YOLO(self._settings.yolo_weights)
        self._loaded = True

    def predict(self, image: Image.Image) -> DetectionResponse:
        if not self._loaded or self._model is None:
            raise RuntimeError("Detector model is not loaded.")

        started = time.perf_counter()
        results = self._model.predict(
            source=image,
            conf=self._settings.confidence_threshold,
            iou=self._settings.iou_threshold,
            device="cpu",
            verbose=False,
        )
        inference_ms = int((time.perf_counter() - started) * 1000)

        detections: list[Detection] = []
        width, height = image.size

        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue
            names = result.names or {}
            for box in boxes:
                class_id = int(box.cls.item())
                confidence = float(box.conf.item())
                x1, y1, x2, y2 = (float(v) for v in box.xyxy[0].tolist())
                detections.append(
                    Detection(
                        class_id=class_id,
                        class_name=str(names.get(class_id, str(class_id))),
                        confidence=confidence,
                        bbox=BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2),
                    )
                )

        return DetectionResponse(
            detections=detections,
            image_size=ImageSize(width=width, height=height),
            inference_ms=inference_ms,
        )
