"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for Atlas Vision AI."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Atlas Vision AI"
    version: str = "1.0.0"
    api_prefix: str = "/api/v1"
    database_url: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5432/atlasvision"
    )
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = Field(default=720, gt=0)
    face_match_threshold: float = Field(default=0.75, ge=0.0, le=1.0)
    liveness_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    duplicate_face_threshold: float = Field(default=0.85, ge=0.0, le=1.0)
    face_embedding_dimensions: int = Field(default=512, gt=0)
    yolo_model: str = "yolo11n.pt"
    yolo_confidence: float = Field(default=0.4, ge=0.0, le=1.0)
    frame_width: int = Field(default=1280, gt=0)
    frame_height: int = Field(default=720, gt=0)
    max_fps: int = Field(default=15, gt=0, le=60)
    max_queue_size: int = Field(default=3, gt=0, le=100)
    max_frame_bytes: int = Field(default=2_000_000, gt=0)
    vision_provider: str = "gpt-4.1-vision"
    vision_model: str = "gpt-4.1-mini"
    vision_api_key: str | None = None
    vision_base_url: str | None = None
    ocr_language: str = "en"
    cache_ttl: int = Field(default=3600, gt=0)
    max_image_size: int = Field(default=10_000_000, gt=0)
    max_document_size: int = Field(default=30_000_000, gt=0)
    screen_capture_fps: int = Field(default=2, gt=0, le=30)
    max_mouse_speed: float = Field(default=1.0, gt=0, le=10)
    playwright_timeout: int = Field(default=30_000, gt=0)
    allow_destructive_actions: bool = False
    environment: str = "development"
    debug: bool = False
    allowed_origins: str = "http://localhost:3000"
    trusted_hosts: str = "localhost,127.0.0.1,testserver"
    max_request_size: int = Field(default=30_000_000, gt=0)
    access_token_secret: str | None = None
    previous_jwt_secret_key: str | None = None
    refresh_token_expire_days: int = Field(default=30, gt=0)
    celery_broker_url: str | None = None
    celery_result_backend: str | None = None
    storage_backend: str = "local"
    storage_local_path: str = "/tmp/atlas-storage"
    s3_bucket: str | None = None
    s3_region: str | None = None
    s3_endpoint_url: str | None = None
    otel_exporter_otlp_endpoint: str | None = None
    model_registry_path: str = "/tmp/atlas-models"

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, value: object) -> object:
        """Accept conventional deployment values such as release/development."""
        if isinstance(value, str) and value.lower() in {
            "release",
            "production",
            "prod",
        }:
            return False
        if isinstance(value, str) and value.lower() in {"development", "dev"}:
            return True
        return value


@lru_cache
def get_settings() -> Settings:
    """Return the cached process-wide settings instance."""
    return Settings()


settings = get_settings()
