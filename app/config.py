import os
from pathlib import Path

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    anthropic_api_key: str = os.environ.get("ANTHROPIC_API_KEY", "")
    claude_model: str = "claude-sonnet-4-5"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    chunk_size: int = 800
    chunk_overlap: int = 120
    top_k: int = 4

    policies_dir: Path = BASE_DIR / "data" / "policies"
    index_dir: Path = BASE_DIR / "storage" / "index"

    class Config:
        env_file = ".env"


settings = Settings()
settings.index_dir.mkdir(parents=True, exist_ok=True)
