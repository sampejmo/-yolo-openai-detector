import base64
import re
from io import BytesIO

from PIL import Image

DATA_URI_PATTERN = re.compile(
    r"^data:image/(?P<format>jpeg|jpg|png|webp);base64,(?P<data>.+)$",
    re.DOTALL | re.IGNORECASE,
)

class ImageDecodeError(ValueError):
    pass


def decode_data_uri(url: str, max_bytes: int) -> Image.Image:
    match = DATA_URI_PATTERN.match(url.strip())
    if not match:
        raise ImageDecodeError(
            "Image URL must be a base64 data URI: data:image/{jpeg|png|webp};base64,..."
        )

    raw = match.group("data")
    try:
        image_bytes = base64.b64decode(raw, validate=True)
    except Exception as exc:
        raise ImageDecodeError("Invalid base64 image data.") from exc

    if len(image_bytes) > max_bytes:
        raise ImageDecodeError(f"Image exceeds maximum size of {max_bytes} bytes.")

    try:
        image = Image.open(BytesIO(image_bytes))
        image.load()
    except Exception as exc:
        raise ImageDecodeError("Unable to decode image bytes.") from exc

    return image.convert("RGB")
