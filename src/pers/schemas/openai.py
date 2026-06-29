import json
import time
import uuid
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from pers.schemas.detection import DetectionResponse


class ModelObject(BaseModel):
    id: str
    object: str = "model"
    created: int
    owned_by: str = "pers"


class ModelListResponse(BaseModel):
    object: str = "list"
    data: list[ModelObject]


class OpenAIErrorDetail(BaseModel):
    message: str
    type: str
    param: str | None = None
    code: str | None = None


class OpenAIErrorResponse(BaseModel):
    error: OpenAIErrorDetail


class HealthResponse(BaseModel):
    status: str = Field(default="ok")


class ImageURL(BaseModel):
    url: str


class TextContentPart(BaseModel):
    type: Literal["text"]
    text: str


class ImageContentPart(BaseModel):
    type: Literal["image_url"]
    image_url: ImageURL


ContentPart = Annotated[TextContentPart | ImageContentPart, Field(discriminator="type")]


class ChatMessage(BaseModel):
    role: str
    content: str | list[ContentPart]


class ChatCompletionRequest(BaseModel):
    model: str
    messages: list[ChatMessage]
    stream: bool | None = False


class ChatMessageResponse(BaseModel):
    role: str = "assistant"
    content: str


class ChatChoice(BaseModel):
    index: int = 0
    message: ChatMessageResponse
    finish_reason: str = "stop"


class Usage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: list[ChatChoice]
    usage: Usage


def detection_response_to_content(response: DetectionResponse) -> str:
    payload = {
        "detections": [
            {
                "class_id": detection.class_id,
                "class_name": detection.class_name,
                "confidence": detection.confidence,
                "bbox": detection.bbox.as_list(),
            }
            for detection in response.detections
        ],
        "image_size": response.image_size.model_dump(),
        "inference_ms": response.inference_ms,
    }
    return json.dumps(payload)


def build_chat_completion_response(model: str, content: str) -> ChatCompletionResponse:
    return ChatCompletionResponse(
        id=f"chatcmpl-{uuid.uuid4().hex[:24]}",
        created=int(time.time()),
        model=model,
        choices=[ChatChoice(message=ChatMessageResponse(content=content))],
        usage=Usage(),
    )
