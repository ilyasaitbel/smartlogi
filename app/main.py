from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.core.logging import setup_logging
from app.core.exceptions import SDMSException
from app.core.exception_handlers import (
    sdms_exception_handler,
    validation_exception_handler,
    unexpected_exception_handler
)
from app.modules.zones.router import router as zones_router

setup_logging()

app = FastAPI(title="SmartLogi SDMS")

# Exception Handlers
app.add_exception_handler(SDMSException, sdms_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, unexpected_exception_handler)

# Routers
app.include_router(zones_router)

@app.get("/")
def root():
    return {"message": "SmartLogi SDMS API"}