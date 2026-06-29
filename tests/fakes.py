from types import SimpleNamespace


class FakeBox:
    def __init__(self, class_id: int, confidence: float, xyxy: list[float]) -> None:
        self.cls = SimpleNamespace(item=lambda: class_id)
        self.conf = SimpleNamespace(item=lambda: confidence)
        self.xyxy = [SimpleNamespace(tolist=lambda: xyxy)]


class FakeResult:
    def __init__(self) -> None:
        self.names = {0: "person"}
        self.boxes = [FakeBox(0, 0.91, [10.0, 20.0, 100.0, 200.0])]
