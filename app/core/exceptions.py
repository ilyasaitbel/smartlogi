class SDMSException(Exception):
    pass


class NotFoundException(SDMSException):
    pass


class ConflictException(SDMSException):
    pass


class ForbiddenException(SDMSException):
    pass


class BusinessRuleException(SDMSException):
    pass


class UnauthorizedException(SDMSException):
    pass


class ServiceUnavailableException(SDMSException):
    pass
