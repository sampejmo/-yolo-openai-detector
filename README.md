# YOLO OpenAI Detector

CPU-only YOLO object detection service with an OpenAI-compatible HTTP API.

Repository: [github.com/sampejmo/-yolo-openai-detector](https://github.com/sampejmo/-yolo-openai-detector)

Send a single base64-encoded image via `POST /v1/chat/completions` and receive bounding-box detections in an OpenAI-shaped JSON response.

## Features

- OpenAI-compatible API (`Authorization: Bearer`, `/v1/chat/completions`, `/v1/models`)
- CPU-only inference (no GPU required)
- Single-image object detection (YOLOv8n)
- Fixed API key authentication (fail closed)
- Synchronous request/response

## Requirements

- Python 3.12+
- Linux (WSL2 or native)
- ~2 GB disk for PyTorch + YOLO weights

## Quick start

```bash
git clone https://github.com/sampejmo/-yolo-openai-detector.git
cd -yolo-openai-detector

python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

cp .env.example .env
# Edit .env — set API_KEY to a secure random string

uvicorn pers.main:app --host 0.0.0.0 --port 8000
```

On first start the server downloads `yolov8n.pt` (~6 MB) and loads it on CPU. This may take 1–2 minutes.

### Verify the server

```bash
curl http://localhost:8000/health
curl -H "Authorization: Bearer your-key" http://localhost:8000/v1/models
```

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `API_KEY` | Yes | — | Bearer token clients must send |
| `MODEL_ID` | No | `yolo-detect-nano` | Model ID exposed via `/v1/models` |
| `YOLO_WEIGHTS` | No | `yolov8n.pt` | Ultralytics weights (auto-downloaded) |
| `CONFIDENCE_THRESHOLD` | No | `0.25` | Minimum detection confidence |
| `IOU_THRESHOLD` | No | `0.45` | NMS IoU threshold |
| `HOST` | No | `0.0.0.0` | Bind address |
| `PORT` | No | `8000` | Bind port |
| `MAX_IMAGE_BYTES` | No | `10485760` | Max decoded image size (10 MB) |

Copy `.env.example` to `.env` and edit before starting the server.

## Example client

```bash
export API_KEY=your-key
python examples/detect_client.py path/to/photo.jpg
```

With custom base URL:

```bash
API_KEY=your-key BASE_URL=http://localhost:8000/v1 python examples/detect_client.py photo.jpg
```

## API usage (OpenAI SDK)

Install the OpenAI SDK separately: `pip install openai`

```python
from openai import OpenAI
import base64
import json

client = OpenAI(api_key="your-key", base_url="http://localhost:8000/v1")

with open("photo.jpg", "rb") as f:
    b64 = base64.b64encode(f.read()).decode()

response = client.chat.completions.create(
    model="yolo-detect-nano",
    messages=[{
        "role": "user",
        "content": [{
            "type": "image_url",
            "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
        }],
    }],
)

detections = json.loads(response.choices[0].message.content)
print(detections)
```

### Example response (inside `assistant.content`)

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

### curl

```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer your-key" \
  -H "Content-Type: application/json" \
  -d '{"model":"yolo-detect-nano","messages":[{"role":"user","content":[{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,..."}}]}]}'
```

## Docker (CPU)

Requires [Docker](https://docs.docker.com/get-docker/) and Docker Compose.

```bash
cp .env.example .env
# Edit .env — set API_KEY

docker compose up --build
```

The first start downloads YOLO weights into a named volume (`ultralytics-cache`). Startup may take 1–2 minutes while the model loads on CPU.

Verify:

```bash
curl http://localhost:8000/health
curl -H "Authorization: Bearer your-key" http://localhost:8000/v1/models
```

Stop:

```bash
docker compose down
```

## Development

```bash
source .venv/bin/activate
pytest -v
ruff check src tests
```

## Project layout

```
src/pers/
  main.py          FastAPI app
  auth.py          Bearer middleware
  config.py        Environment settings
  routes/          HTTP endpoints
  services/        Image decode + YOLO detector
  schemas/         Pydantic models
tests/             pytest suite
examples/          Example client script
docs/              Architecture + API compatibility
Dockerfile         CPU container image
docker-compose.yml One-command deployment
```

## Documentation

- [Architecture](docs/architecture.md)
- [API compatibility matrix](docs/api-compatibility.md)
- [AGENTS.md](AGENTS.md) — project constitution for coding agents

## Limitations (v1)

- Single base64 image per request (no URL images, no video)
- Detection only (no tracking, no segmentation)
- CPU only (no GPU)
- No streaming (`stream: true` rejected)
- Fixed single API key

## License

MIT — see [LICENSE](LICENSE).
