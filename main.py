import logging

from fastapi import FastAPI

from app.core.logging import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title="SmartLogi SDMS API",
    description="API de gestion et de suivi des livraisons SmartLogi.",
    version="0.1.0",
)


@app.get("/", tags=["Accueil"])
def read_root() -> dict[str, str]:
    """Health endpoint for the initial project setup."""
    return {"message": "SmartLogi SDMS API opérationnelle"}
