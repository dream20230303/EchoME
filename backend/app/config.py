from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment / .env file."""

    # Legacy — kept for backward compat, but provider config is now in settings.json
    elevenlabs_api_key: str = ""
    storage_dir: Path = Path(__file__).resolve().parent.parent / "storage"
    max_upload_size_mb: int = 50
    max_samples_per_voice: int = 25
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:5174", "http://localhost"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
