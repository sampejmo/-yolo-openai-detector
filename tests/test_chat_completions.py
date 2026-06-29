import base64
import json
from io import BytesIO

from PIL import Image

from tests.fakes import FakeResult


def jpeg_data_uri(width: int = 64, height: int = 64) -> str:
    image = Image.new("RGB", (width, height), color="red")
    buffer = BytesIO()
    image.save(buffer, format="JPEG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def chat_payload(image_url: str, *, model: str = "yolo-detect-nano", stream: bool = False) -> dict:
    return {
        "model": model,
        "stream": stream,
        "messages": [
            {
                "role": "user",
                "content": [{"type": "image_url", "image_url": {"url": image_url}}],
            }
        ],
    }


def test_chat_completions_success(client, auth_headers, mock_detector) -> None:
    mock_detector._model.predict.return_value = [FakeResult()]

    response = client.post(
        "/v1/chat/completions",
        headers=auth_headers,
        json=chat_payload(jpeg_data_uri(640, 480)),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["object"] == "chat.completion"
    assert body["model"] == "yolo-detect-nano"
    assert body["choices"][0]["message"]["role"] == "assistant"
    assert body["choices"][0]["finish_reason"] == "stop"

    content = json.loads(body["choices"][0]["message"]["content"])
    assert content["image_size"] == {"width": 640, "height": 480}
    assert len(content["detections"]) == 1
    assert content["detections"][0]["class_name"] == "person"
    assert content["detections"][0]["bbox"] == [10.0, 20.0, 100.0, 200.0]


def test_chat_completions_requires_auth(client) -> None:
    response = client.post("/v1/chat/completions", json=chat_payload(jpeg_data_uri()))
    assert response.status_code == 401


def test_chat_completions_rejects_stream(client, auth_headers) -> None:
    response = client.post(
        "/v1/chat/completions",
        headers=auth_headers,
        json=chat_payload(jpeg_data_uri(), stream=True),
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "stream_not_supported"


def test_chat_completions_rejects_unknown_model(client, auth_headers) -> None:
    response = client.post(
        "/v1/chat/completions",
        headers=auth_headers,
        json=chat_payload(jpeg_data_uri(), model="unknown"),
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "model_not_found"


def test_chat_completions_rejects_missing_image(client, auth_headers) -> None:
    response = client.post(
        "/v1/chat/completions",
        headers=auth_headers,
        json={
            "model": "yolo-detect-nano",
            "messages": [{"role": "user", "content": "hello"}],
        },
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "missing_image"


def test_chat_completions_rejects_multiple_images(client, auth_headers) -> None:
    uri = jpeg_data_uri()
    response = client.post(
        "/v1/chat/completions",
        headers=auth_headers,
        json={
            "model": "yolo-detect-nano",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": uri}},
                        {"type": "image_url", "image_url": {"url": uri}},
                    ],
                }
            ],
        },
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "too_many_images"


def test_chat_completions_rejects_invalid_image(client, auth_headers) -> None:
    response = client.post(
        "/v1/chat/completions",
        headers=auth_headers,
        json=chat_payload("data:image/jpeg;base64,%%%"),
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_image"


def test_chat_completions_rejects_oversized_image(client, auth_headers, settings) -> None:
    settings.max_image_bytes = 10
    response = client.post(
        "/v1/chat/completions",
        headers=auth_headers,
        json=chat_payload(jpeg_data_uri()),
    )
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "invalid_image"
