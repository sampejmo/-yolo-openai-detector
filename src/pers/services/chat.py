from pers.errors import openai_error
from pers.schemas.openai import ChatCompletionRequest, ImageContentPart


def extract_single_image_url(request: ChatCompletionRequest) -> str:
    image_urls: list[str] = []

    for message in request.messages:
        if isinstance(message.content, str):
            continue
        for part in message.content:
            if isinstance(part, ImageContentPart):
                image_urls.append(part.image_url.url)

    if not image_urls:
        raise openai_error(400, "No image provided in request messages.", code="missing_image")
    if len(image_urls) > 1:
        raise openai_error(
            400,
            "Exactly one image is supported per request.",
            code="too_many_images",
        )
    return image_urls[0]
