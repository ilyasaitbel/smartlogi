import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.core.exceptions import (
    BusinessRuleException, ConflictException, ForbiddenException, NotFoundException, SDMSException, UnauthorizedException, ServiceUnavailableException,
)

logger = logging.getLogger(__name__)
STATUS = {
    NotFoundException: (404, "not_found"),
    ConflictException: (409, "conflict"),
    ForbiddenException: (403, "forbidden"),
    BusinessRuleException: (422, "business_rule"),
    ServiceUnavailableException: (503, "service_unavailable"),
}


def failure(status, code, message, details=None, headers=None):
    return JSONResponse(
        status_code=status, headers=headers,
        content={"error": {"code": code, "message": message, "details": details}},
    )


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(SDMSException)
    async def domain_error(_request: Request, exc: SDMSException):
        if isinstance(exc, UnauthorizedException):
            return failure(401, 401, str(exc), headers={"WWW-Authenticate": "Bearer"})
        for kind, (status, code) in STATUS.items():
            if isinstance(exc, kind):
                return failure(status, code, str(exc))
        return failure(500, "internal_error", "Erreur interne.")

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, exc: RequestValidationError):
        details = [{"path": list(x["loc"]), "message": x["msg"]} for x in exc.errors()]
        return failure(422, "validation_error", "Données invalides.", details)

    @app.exception_handler(HTTPException)
    async def http_error(_request: Request, exc: HTTPException):
        return failure(exc.status_code, "http_error", str(exc.detail), headers=exc.headers)

    @app.exception_handler(Exception)
    async def unexpected_error(_request: Request, exc: Exception):
        # Ne pas journaliser les paramètres SQL : ils peuvent contenir des données personnelles.
        logger.error("Erreur technique non gérée (%s)", type(exc).__name__)
        return failure(500, "internal_error", "Erreur interne.")
