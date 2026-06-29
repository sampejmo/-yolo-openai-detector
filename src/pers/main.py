from contextlib import asynccontextmanager
from functools import lru_cache

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from pers.auth import APIKeyMiddleware
from pers.config import Settings, get_settings
from pers.routes import health, models
from pers.services.detector import DetectorService


@lru_cache
def get_cached_settings() -> Settings:
    return get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    detector: DetectorService = app.state.detector
    if not detector.is_loaded:
        detector.load()
    yield


async def openai_http_exception_handler(_request: Request, exc: HTTPException) -> JSONResponse:
    if isinstance(exc.detail, dict) and "error" in exc.detail:
        return JSONResponse(status_code=exc.status_code, content=exc.detail)
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"message": str(exc.detail)}},
    )


def create_app(
    settings: Settings | None = None,
    detector: DetectorService | None = None,
) -> FastAPI:
    app_settings = settings or get_cached_settings()
    app_detector = detector or DetectorService(app_settings)

    app = FastAPI(title="Pers YOLO Detection API", lifespan=lifespan)
    app.state.settings = app_settings
    app.state.detector = app_detector
    app.add_middleware(APIKeyMiddleware, settings=app_settings)
    app.add_exception_handler(HTTPException, openai_http_exception_handler)

    if settings is not None:
        app.dependency_overrides[get_settings] = lambda: app_settings

    app.include_router(health.router)
    app.include_router(models.router)
    return app


app = create_app()


def get_detector(request: Request) -> DetectorService:
    return request.app.state.detector
