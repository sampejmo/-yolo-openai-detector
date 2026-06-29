# AGENTS.md — Pers Project Constitution

## Discovery Summary

- **Domain problem:** GPU-less machines need a self-hosted object detection API that clients can call with standard OpenAI SDK patterns.
- **Product shape:** Synchronous vision inference server — not an LLM proxy, not a tracker, not a video pipeline.
- **Stack:** Python 3.12, FastAPI, Ultralytics YOLOv8n (CPU), Pillow, pytest.
- **Rejected alternatives:** GPU inference, object tracking (ByteTrack), segmentation, background jobs (Celery/Redis), custom non-OpenAI API shape.
- **First release scope:** Single base64 image per request → bounding-box detections in OpenAI `chat.completion` response.

## Mission

Deliver a **CPU-only YOLO object detection service** with an **OpenAI-compatible HTTP interface** and **fixed API key** authentication. Clients must be able to use `OPENAI_API_KEY` + `OPENAI_BASE_URL` with no custom SDK.

## Architecture

| Component | Responsibility |
|---|---|
| `src/pers/main.py` | FastAPI app entry, lifespan, router registration |
| `src/pers/config.py` | Environment settings (pydantic-settings) |
| `src/pers/auth.py` | Bearer token middleware — fail closed |
| `src/pers/routes/` | HTTP endpoints (`health`, `models`, `chat`) |
| `src/pers/schemas/` | Pydantic request/response models |
| `src/pers/services/image.py` | Base64 decode and validation |
| `src/pers/services/detector.py` | YOLO CPU inference wrapper |

**Data flow:** Client → auth middleware → parse OpenAI request → extract base64 image → decode → YOLO predict (CPU) → format detections JSON → OpenAI response envelope.

## Non-negotiable invariants

1. **Auth fail closed** — reject missing/wrong API key before any inference.
2. **Exactly one image** per request — reject zero or multiple images.
3. **Detection only** — no tracking IDs, no frame state, no segmentation masks.
4. **Synchronous only** — no background jobs, queues, or async task IDs.
5. **CPU only** — `device="cpu"` hardcoded in detector; no CUDA.
6. **Base64 input only** — `data:image/...;base64,...` in message content (v1).
7. **No secrets in repo** — `.env` is gitignored; never log API keys or image data.

## Forbidden actions

- Push directly to `main` (protected branch — pull requests only).
- Commit `.env`, credentials, tokens, or real API keys.
- Add tracking, segmentation, video processing, or background job systems.
- Add GPU/CUDA dependencies or code paths.
- Access production databases or external services beyond model weight download.
- Remove or skip tests without documenting why in the MR report.
- Merge your own MR without human/strategic review.

## Workflow

1. Read this file before any task.
2. Work on a feature branch: `feature/wo-N-short-description`.
3. One work order = one pull request.
4. PR title format: `[WO-N] Short description`.
5. Run `pytest` and `ruff check` before opening PR.
6. Push to GitHub: `https://github.com/sampejmo/-yolo-openai-detector.git`
7. Report: files changed, tests run (with output), risks, follow-ups.

## Testing

- **Required:** `pytest` must pass for every MR.
- **Unit tests:** auth, image decode, schema validation, detector (mocked).
- **Integration tests:** full HTTP round-trip with httpx (from WO-3 onward).
- **Skipped tests:** report explicitly — skipped ≠ passed.
- **Commands:**
  ```bash
  source .venv/bin/activate
  pytest -v
  ruff check src tests
  ```

## Documentation

Update when behavior or API surface changes:

| File | When to update |
|---|---|
| `README.md` | Install, config, usage changes |
| `docs/architecture.md` | Component or data-flow changes |
| `docs/api-compatibility.md` | API contract changes |
| `.env.example` | New/changed environment variables |

## Reporting

Every executor report must include:

1. **Summary** — what was done.
2. **Files changed** — list with purpose.
3. **Tests** — exact commands and pass/fail output.
4. **Evidence** — manual checks if applicable.
5. **Risks / follow-ups** — anything uncertain or deferred.

## Definition of done (per MR)

- [ ] Scope matches work order — no unrelated changes.
- [ ] All tests pass.
- [ ] No secrets in diff.
- [ ] Docs updated if API/behavior changed.
- [ ] Ruff clean.
- [ ] MR opened (not direct push to main).
