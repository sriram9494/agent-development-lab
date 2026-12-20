
"""Load application and language-model settings from environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed settings used to configure the FastAPI app and Ollama client.

    Values may be supplied through environment variables or the backend `.env`
    file; the defaults support local development.
    """

    APP_NAME: str = "Agent Development Lab"
    APP_VERSION: str = "0.1.0"
    API_PREFIX: str = "/api/v1"
    DEBUG: bool = True
    OLLAMA_BASE_URL: str = (
        "http://host.docker.internal:11434"
        if Path("/.dockerenv").exists()
        else "http://localhost:11434"
    )
    OLLAMA_MODEL: str = "qwen2.5:3b"
    OLLAMA_EMBEDDING_MODEL: str = "nomic-embed-text"
    KNOWLEDGE_DIR: str = "backend/data/knowledge"
    CHROMA_PERSIST_DIR: str = "backend/data/chroma"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()