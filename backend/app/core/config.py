"""
Centralized application configuration.
All values are loaded from environment variables (see .env.template).
Never hardcode secrets here.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # General
    APP_NAME: str = "CivicAI Backend"
    ENVIRONMENT: str = "development"  # development | staging | production
    API_V1_PREFIX: str = "/api/v1"
    ALLOWED_ORIGINS: str = "http://localhost:5173"  # comma-separated

    # Firebase
    FIREBASE_PROJECT_ID: str
    FIREBASE_CREDENTIALS_JSON: str = ""  # path to service account json, OR raw json in prod via Secret Manager
    FIREBASE_STORAGE_BUCKET: str

    # Gemini
    GEMINI_API_KEY: str
    GEMINI_VISION_MODEL: str = "gemini-2.5-flash"
    GEMINI_TEXT_MODEL: str = "gemini-2.5-flash"
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"

    # Google Maps
    GOOGLE_MAPS_API_KEY: str = ""

    # Duplicate detection tuning
    DUPLICATE_RADIUS_METERS: int = 100
    DUPLICATE_SIMILARITY_THRESHOLD: float = 0.85

    # AI confidence gate
    CLASSIFICATION_CONFIDENCE_THRESHOLD: float = 0.90

    @property
    def allowed_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
