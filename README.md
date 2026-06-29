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
cd yolo-openai-detector
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

cp .env.example .env
# Edit .env — set API_KEY

uvicorn pers.main:app --host 0.0.0.0 --port 8000
```

Verify:

```bash
curl http://localhost:8000/health
curl -H "Authorization: Bearer your-key" http://localhost:8000/v1/models
```

## Configuration

See `.env.example` for all variables. Required:

| Variable | Description |
|---|---|
| `API_KEY` | Bearer token clients must send |

## API usage

```python
from openai import OpenAI
import base64, json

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

Or with curl:

```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer your-key" \
  -H "Content-Type: application/json" \
  -d '{"model":"yolo-detect-nano","messages":[{"role":"user","content":[{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,..."}}]}]}'
```

## Development

```bash
source .venv/bin/activate
pytest -v
ruff check src tests
```

## Documentation

- [Architecture](docs/architecture.md)
- [API compatibility matrix](docs/api-compatibility.md)
- [AGENTS.md](AGENTS.md) — project constitution for coding agents

## License

MIT — see [LICENSE](LICENSE).
