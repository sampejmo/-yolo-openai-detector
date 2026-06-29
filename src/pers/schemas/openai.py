from pydantic import BaseModel, Field


class ModelObject(BaseModel):
    id: str
    object: str = "model"
    created: int
    owned_by: str = "pers"


class ModelListResponse(BaseModel):
    object: str = "list"
    data: list[ModelObject]


class OpenAIErrorDetail(BaseModel):
    message: str
    type: str
    param: str | None = None
    code: str | None = None


class OpenAIErrorResponse(BaseModel):
    error: OpenAIErrorDetail


class HealthResponse(BaseModel):
    status: str = Field(default="ok")
