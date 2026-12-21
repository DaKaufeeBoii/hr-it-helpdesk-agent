"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = ""
    gemini_api_key: str = ""
    openai_model: str = "gemini-3.5-flash-lite"
    openai_embedding_model: str = "text-embedding-3-small"
    openai_base_url: str | None = "https://generativelanguage.googleapis.com/v1beta/openai/"

    def model_post_init(self, __context: object) -> None:
        if not self.openai_api_key and self.gemini_api_key:
            self.openai_api_key = self.gemini_api_key

    database_url: str = "postgresql://helpdesk:helpdesk_pass@localhost:5432/helpdesk_db"
    qdrant_url: str | None = "http://localhost:6333"
    qdrant_collection: str = "hr_it_policies"

    stt_provider: str = "groq"
    stt_model: str = "whisper-large-v3-turbo"
    tts_provider: str = "edge"

    monday_api_key: str | None = None
    monday_board_id: str | None = None

    policies_dir: Path = BASE_DIR / "data" / "policies"


@lru_cache
def get_settings() -> Settings:
    return Settings()
