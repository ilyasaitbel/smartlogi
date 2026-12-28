from pathlib import Path
import os
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str | None = None
    JWT_SECRET_KEY: str = Field(min_length=32)
    JWT_EXPIRE_MINUTES: int = Field(default=60, gt=0)
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-20b"
    GROQ_TIMEOUT_SECONDS: float = Field(default=15, gt=0)
    PROOF_DIR: Path = Path('var/proofs')

    # Une démo hébergée ne doit jamais offrir des écritures publiques par défaut.
    DEMO_READ_ONLY: bool = Field(default_factory=lambda: os.getenv("VERCEL") == "1")
    PROOF_STORAGE: Literal["filesystem", "database"] = Field(
        default_factory=lambda: "database" if os.getenv("VERCEL") == "1" else "filesystem"
    )
    CORS_ORIGINS: list[str] = Field(default_factory=lambda: [
        "http://127.0.0.1:5174", "http://localhost:5174",
        *(["https://smartlogi-ilyas.vercel.app"] if os.getenv("VERCEL") == "1" else []),
    ])

    model_config = SettingsConfigDict(env_file=".env")

    @model_validator(mode="after")
    def configure_database(self):
        if not self.DATABASE_URL:
            # Fallback exclusivement sur Vercel, sur un fichier fictif immuable.
            fixture = Path(__file__).resolve().parents[1] / "demo" / "demo.sqlite3"
            if os.getenv("VERCEL") != "1" or not fixture.is_file():
                raise ValueError("DATABASE_URL doit être configuré.")
            self.DATABASE_URL = f"sqlite:///file:{fixture.as_posix()}?mode=ro&uri=true"
            self.DEMO_READ_ONLY = True
            self.PROOF_STORAGE = "database"
        return self


settings = Settings()
