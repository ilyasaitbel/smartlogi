from fastapi import FastAPI
from app.core.logging import setup_logging

setup_logging()

app = FastAPI(title="SmartLogi SDMS")


@app.get("/")
def root():
    return {"message": "SmartLogi SDMS API"}