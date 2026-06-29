#!/usr/bin/env python3
"""Example client for the Pers YOLO detection API.

Usage:
    python examples/detect_client.py path/to/image.jpg
    python examples/detect_client.py path/to/image.jpg --base-url http://localhost:8000/v1

Environment variables:
    API_KEY or OPENAI_API_KEY — bearer token (required)
    BASE_URL or OPENAI_BASE_URL — API base URL (default: http://localhost:8000/v1)
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os

import httpx


def _env(name: str, fallback: str | None = None) -> str | None:
    return os.environ.get(name) or fallback


def image_to_data_uri(path: str) -> str:
    mime, _ = mimetypes.guess_type(path)
    if mime not in {"image/jpeg", "image/png", "image/webp"}:
        raise SystemExit(f"Unsupported image type: {mime or 'unknown'} (use JPEG, PNG, or WebP)")

    with open(path, "rb") as handle:
        encoded = base64.b64encode(handle.read()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def detect(image_path: str, *, base_url: str, api_key: str, model: str) -> dict:
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": image_to_data_uri(image_path)},
                    }
                ],
            }
        ],
    }
    response = httpx.post(
        f"{base_url.rstrip('/')}/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json=payload,
        timeout=120.0,
    )
    if response.status_code >= 400:
        raise SystemExit(f"API error {response.status_code}: {response.text}")

    body = response.json()
    return json.loads(body["choices"][0]["message"]["content"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect objects via OpenAI-compatible API")
    parser.add_argument("image", help="Path to a JPEG, PNG, or WebP image")
    parser.add_argument(
        "--base-url",
        default=_env("BASE_URL", _env("OPENAI_BASE_URL", "http://localhost:8000/v1")),
        help="API base URL",
    )
    parser.add_argument(
        "--api-key",
        default=_env("API_KEY", _env("OPENAI_API_KEY")),
        help="Bearer API key (or set API_KEY / OPENAI_API_KEY)",
    )
    parser.add_argument("--model", default="yolo-detect-nano", help="Model ID")
    args = parser.parse_args()

    if not args.api_key:
        raise SystemExit("Missing API key. Set API_KEY or pass --api-key.")

    if not os.path.isfile(args.image):
        raise SystemExit(f"Image not found: {args.image}")

    result = detect(args.image, base_url=args.base_url, api_key=args.api_key, model=args.model)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
