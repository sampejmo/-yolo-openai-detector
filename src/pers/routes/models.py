from fastapi import APIRouter, Depends

from pers.config import Settings, get_settings
from pers.schemas.openai import ModelListResponse, ModelObject

router = APIRouter(prefix="/v1", tags=["models"])

MODEL_CREATED = 1719619200


def _model_object(model_id: str) -> ModelObject:
    return ModelObject(id=model_id, created=MODEL_CREATED)


@router.get("/models", response_model=ModelListResponse)
async def list_models(settings: Settings = Depends(get_settings)) -> ModelListResponse:
    return ModelListResponse(data=[_model_object(settings.model_id)])


@router.get("/models/{model_id}", response_model=ModelObject)
async def get_model(model_id: str, settings: Settings = Depends(get_settings)) -> ModelObject:
    if model_id != settings.model_id:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404,
            detail={
                "error": {
                    "message": f"The model '{model_id}' does not exist.",
                    "type": "invalid_request_error",
                    "param": "model",
                    "code": "model_not_found",
                }
            },
        )
    return _model_object(model_id)
