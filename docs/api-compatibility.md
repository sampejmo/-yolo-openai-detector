# OpenAI API Compatibility Matrix

## Authentication

| Feature | v1 | Notes |
|---|---|---|
| `Authorization: Bearer <key>` | Yes | Fixed server-side `API_KEY` |
| Missing key → 401 | Yes | OpenAI-shaped error body |
| Wrong key → 401 | Yes | Fail closed |

## Endpoints

| Endpoint | v1 | Notes |
|---|---|---|
| `GET /health` | Yes | No auth required |
| `GET /v1/models` | Yes | Lists `yolo-detect-nano` |
| `GET /v1/models/{id}` | Yes | Model detail |
| `POST /v1/chat/completions` | Yes | Primary detection endpoint |
| `POST /v1/embeddings` | No | N/A |
| `POST /v1/images/generations` | No | N/A |

## Chat Completions — Request

| Feature | v1 | Notes |
|---|---|---|
| `model` field | Yes | Must match configured model ID |
| `messages[].content[]` with `image_url` | Yes | Primary input method |
| Base64 `data:image/...;base64,...` | Yes | Only supported image format |
| HTTPS URL images | No | Deferred to v1.1 |
| Exactly one image | Yes | 400 if zero or multiple |
| Text + image in same message | Yes | Text ignored; image used |
| `stream: true` | No | Rejected with 400 |

## Chat Completions — Response

| Feature | v1 | Notes |
|---|---|---|
| `id`, `object`, `created`, `model` | Yes | Standard envelope |
| `choices[].message.role = "assistant"` | Yes | |
| `choices[].message.content` = JSON string | Yes | Detection results inside |
| `choices[].finish_reason = "stop"` | Yes | |
| `usage` field | Yes | Stub (zeros) |

## Detection JSON (inside `content`)

```json
{
  "detections": [
    {
      "class_id": 0,
      "class_name": "person",
      "confidence": 0.91,
      "bbox": [120.5, 80.2, 340.1, 520.8]
    }
  ],
  "image_size": {"width": 640, "height": 480},
  "inference_ms": 142
}
```

| Field | Type | Description |
|---|---|---|
| `detections[].class_id` | int | COCO class index |
| `detections[].class_name` | string | Human-readable label |
| `detections[].confidence` | float | 0.0–1.0 |
| `detections[].bbox` | [x1,y1,x2,y2] | Pixel coordinates |
| `image_size` | object | Input dimensions |
| `inference_ms` | int | CPU inference time |

## Error responses

| Status | Condition | `error.code` |
|---|---|---|
| 401 | Missing bearer token | `missing_api_key` |
| 401 | Wrong API key | `invalid_api_key` |
| 400 | `stream: true` | `stream_not_supported` |
| 400 | Unknown model | `model_not_found` |
| 400 | No image in messages | `missing_image` |
| 400 | Multiple images | `too_many_images` |
| 400 | Invalid base64 or format | `invalid_image` |
| 413 | Image exceeds `MAX_IMAGE_BYTES` | `invalid_image` |
| 404 | Unknown model ID on `GET /v1/models/{id}` | `model_not_found` |
| 422 | Malformed JSON body | FastAPI validation error |

All error bodies follow the OpenAI shape:

```json
{
  "error": {
    "message": "Human-readable description.",
    "type": "invalid_request_error",
    "param": null,
    "code": "error_code"
  }
}
```

## Client configuration

```python
from openai import OpenAI

client = OpenAI(
    api_key="<API_KEY>",
    base_url="http://localhost:8000/v1",
)
```

Environment variables (standard OpenAI pattern):

```
OPENAI_API_KEY=<API_KEY>
OPENAI_BASE_URL=http://localhost:8000/v1
```
