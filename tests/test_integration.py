"""Integration tests for the full HTTP API surface."""

import json

from tests.test_chat_completions import chat_payload, jpeg_data_uri


def test_full_detection_flow(client, auth_headers, mock_detector) -> None:
    """End-to-end: health → models → chat/completions."""
    health = client.get("/health")
    assert health.status_code == 200

    models = client.get("/v1/models", headers=auth_headers)
    assert models.status_code == 200
    model_id = models.json()["data"][0]["id"]

    detect = client.post(
        "/v1/chat/completions",
        headers=auth_headers,
        json=chat_payload(jpeg_data_uri(320, 240), model=model_id),
    )
    assert detect.status_code == 200

    content = json.loads(detect.json()["choices"][0]["message"]["content"])
    assert content["image_size"] == {"width": 320, "height": 240}
    assert "inference_ms" in content
    assert isinstance(content["detections"], list)


def test_openai_client_env_pattern(client, auth_headers) -> None:
    """Verify standard Bearer header works (mirrors OPENAI_API_KEY usage)."""
    response = client.get(
        "/v1/models/yolo-detect-nano",
        headers={"Authorization": "Bearer test-secret-key"},
    )
    assert response.status_code == 200
    assert response.json()["id"] == "yolo-detect-nano"
