from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    PROOF_DIR: Path = Path('var/proofs')

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
