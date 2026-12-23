from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET_KEY: str = Field(min_length=32)
    JWT_EXPIRE_MINUTES: int = Field(default=60, gt=0)
    PROOF_DIR: Path = Path('var/proofs')

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
