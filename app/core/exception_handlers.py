import logging

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.core.exceptions import (
    SDMSException,
    NotFoundException,
    ConflictException,
    ForbiddenException,
    BusinessRuleException
)


async def sdms_exception_handler(request: Request, exc: SDMSException):
    status_code = 400

    if isinstance(exc, NotFoundException):
        status_code = 404
    elif isinstance(exc, ConflictException):
        status_code = 409
    elif isinstance(exc, ForbiddenException):
        status_code = 403
    elif isinstance(exc, BusinessRuleException):
        status_code = 422

    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": status_code, "message": str(exc)}}
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": {"code": 422, "message": "Données invalides"}}
    )


async def unexpected_exception_handler(request: Request, exc: Exception):
    logging.error("Erreur interne", exc_info=exc)

    return JSONResponse(
        status_code=500,
        content={"error": {"code": 500, "message": "Erreur interne du serveur"}}
    )