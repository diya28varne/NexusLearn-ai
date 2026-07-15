"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_INSECURE_JWT_SECRETS = frozenset({"change-me-in-production", "test-secret-key", "changeme"})


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    environment: Literal["development", "staging", "production"] = "development"
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:3000,http://localhost:8080"

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "smart_virtual_classroom"

    firebase_project_id: str = "your-project-id"
    firebase_credentials_path: str = "./firebase-credentials.json"
    dev_auth_bypass: bool = False

    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    session_token_expire_minutes: int = 120

    llm_provider: Literal["openai", "gemini", "ollama", "mock"] = "mock"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    llm_timeout_seconds: int = 30
    ollama_base_url: str = "http://localhost:11434"
    dev_ai_mock: bool = True
    ai_rate_limit_per_minute: int = 30

    enable_metrics: bool = True
    enable_api_docs: bool = True

    library_upload_dir: str = "./uploads/library"
    chroma_enabled: bool = False
    chroma_host: str = "localhost"
    chroma_port: int = 8001

    code_execution_timeout_seconds: int = 5

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        if self.environment != "production":
            return self

        if self.dev_auth_bypass:
            raise ValueError("DEV_AUTH_BYPASS must be false in production")

        if self.jwt_secret in _INSECURE_JWT_SECRETS or len(self.jwt_secret) < 32:
            raise ValueError("JWT_SECRET must be a strong secret (32+ chars) in production")

        if self.llm_provider == "mock" or self.dev_ai_mock:
            raise ValueError("Configure a real LLM provider and set DEV_AI_MOCK=false in production")

        cred_path = Path(self.firebase_credentials_path)
        if not cred_path.is_file():
            raise ValueError("Firebase credentials file is required in production")

        if not self.cors_origin_list or "*" in self.cors_origin_list:
            raise ValueError("CORS_ORIGINS must list explicit allowed origins in production")

        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
