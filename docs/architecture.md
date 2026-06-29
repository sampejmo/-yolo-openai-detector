# Architecture

## Overview

Pers is a synchronous, CPU-only object detection API server. It accepts a single base64-encoded image via an OpenAI-compatible `POST /v1/chat/completions` endpoint and returns bounding-box detections in the assistant message content.

## Components

```
Client (OpenAI SDK)
    │
    ▼
┌──────────────────────────────────────┐
│  FastAPI Application                 │
│  ┌────────────┐  ┌────────────────┐  │
│  │ Auth       │  │ Routes         │  │
│  │ Middleware │→ │ /health        │  │
│  │            │  │ /v1/models     │  │
│  │            │  │ /v1/chat/...   │  │
│  └────────────┘  └───────┬────────┘  │
│                          │           │
│  ┌───────────────────────▼────────┐  │
│  │ Services                       │  │
│  │  image.py  — base64 → PIL      │  │
│  │  detector.py — YOLO CPU predict│  │
│  └────────────────────────────────┘  │
└──────────────────────────────────────┘
```

## Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| HTTP | FastAPI + Uvicorn |
| ML | Ultralytics YOLOv8n, PyTorch (CPU) |
| Image | Pillow |
| Config | pydantic-settings + python-dotenv |
| Tests | pytest, httpx, pytest-asyncio |

## Request lifecycle

1. Client sends `POST /v1/chat/completions` with Bearer token and base64 image in message content.
2. Auth middleware validates API key (fail closed).
3. Request parser extracts exactly one `image_url` with `data:image/...;base64,...` URL.
4. Image service decodes base64 → PIL Image, validates size.
5. Detector service runs YOLO predict on CPU.
6. Results formatted as JSON string in `choices[0].message.content`.
7. OpenAI-shaped response returned.

## Deployment

- **Development:** WSL2 Ubuntu, `uvicorn` directly or editable install.
- **Docker:** `docker compose up --build` — single CPU container, PyTorch CPU wheel, YOLO weights cached in a named volume.

## Explicit exclusions

- No object tracking (ByteTrack, BoT-SORT).
- No segmentation masks.
- No video/multi-frame processing.
- No background job queue.
- No GPU inference path.
