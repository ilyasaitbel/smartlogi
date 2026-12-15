class SDMSException(Exception):
    """Base for expected SmartLogi application errors."""

    status_code = 422
    code = "sdms_error"

    def __init__(self, message: str, *, details: object | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class NotFoundError(SDMSException):
    status_code = 404
    code = "not_found"


class ConflictError(SDMSException):
    status_code = 409
    code = "conflict"


class AccessDeniedError(SDMSException):
    status_code = 403
    code = "access_denied"


class BusinessRuleError(SDMSException):
    status_code = 422
    code = "business_rule_violation"
