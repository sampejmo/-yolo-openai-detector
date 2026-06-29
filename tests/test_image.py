import base64
from io import BytesIO

import pytest
from PIL import Image

from pers.services.image import ImageDecodeError, decode_data_uri


def _jpeg_data_uri(width: int = 32, height: int = 32, color: str = "red") -> str:
    image = Image.new("RGB", (width, height), color=color)
    buffer = BytesIO()
    image.save(buffer, format="JPEG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def test_decode_valid_jpeg() -> None:
    image = decode_data_uri(_jpeg_data_uri(), max_bytes=1_000_000)
    assert image.size == (32, 32)
    assert image.mode == "RGB"


def test_decode_rejects_non_data_uri() -> None:
    with pytest.raises(ImageDecodeError, match="base64 data URI"):
        decode_data_uri("https://example.com/image.jpg", max_bytes=1_000_000)


def test_decode_rejects_invalid_base64() -> None:
    with pytest.raises(ImageDecodeError, match="Invalid base64"):
        decode_data_uri("data:image/jpeg;base64,%%%", max_bytes=1_000_000)


def test_decode_rejects_oversized_image() -> None:
    uri = _jpeg_data_uri()
    with pytest.raises(ImageDecodeError, match="exceeds maximum size"):
        decode_data_uri(uri, max_bytes=10)


def test_decode_png_data_uri() -> None:
    image = Image.new("RGB", (16, 16), color="blue")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    uri = f"data:image/png;base64,{encoded}"
    decoded = decode_data_uri(uri, max_bytes=1_000_000)
    assert decoded.size == (16, 16)
