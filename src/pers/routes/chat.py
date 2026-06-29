from fastapi import APIRouter, Depends

from pers.config import Settings, get_settings
from pers.deps import get_detector
from pers.errors import openai_error
from pers.schemas.openai import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    build_chat_completion_response,
    detection_response_to_content,
)
from pers.services.chat import extract_single_image_url
from pers.services.detector import DetectorService
from pers.services.image import ImageDecodeError, decode_data_uri

router = APIRouter(prefix="/v1", tags=["chat"])


@router.post("/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(
    request: ChatCompletionRequest,
    settings: Settings = Depends(get_settings),
    detector: DetectorService = Depends(get_detector),
) -> ChatCompletionResponse:
    if request.stream:
        raise openai_error(400, "Streaming is not supported.", code="stream_not_supported")

    if request.model != settings.model_id:
        raise openai_error(
            400,
            f"The model '{request.model}' does not exist.",
            code="model_not_found",
            param="model",
        )

    image_url = extract_single_image_url(request)

    try:
        image = decode_data_uri(image_url, settings.max_image_bytes)
    except ImageDecodeError as exc:
        status_code = 413 if "exceeds maximum size" in str(exc) else 400
        raise openai_error(status_code, str(exc), code="invalid_image") from exc

    detection_result = detector.predict(image)
    content = detection_response_to_content(detection_result)
    return build_chat_completion_response(settings.model_id, content)
