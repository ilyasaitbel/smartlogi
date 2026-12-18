from app.core.exceptions import (
    BusinessRuleException, ConflictException, ForbiddenException, NotFoundException,
)


class ColisNotFound(NotFoundException):
    pass


class ColisConflict(ConflictException):
    pass


class LivreurNonAssigne(ForbiddenException):
    pass


class ColisInvalid(BusinessRuleException):
    pass
