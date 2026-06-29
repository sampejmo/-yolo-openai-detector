from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    api_key: str
    model_id: str = "yolo-detect-nano"
    yolo_weights: str = "yolov8n.pt"
    confidence_threshold: float = 0.25
    iou_threshold: float = 0.45
    host: str = "0.0.0.0"
    port: int = 8000
    max_image_bytes: int = 10_485_760


def get_settings() -> Settings:
    return Settings()
