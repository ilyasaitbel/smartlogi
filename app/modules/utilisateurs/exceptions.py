from app.core.exceptions import ConflictException, NotFoundException, UnauthorizedException


class UtilisateurNotFoundException(NotFoundException):
    pass


class UtilisateurAlreadyExistsException(ConflictException):
    pass


class InvalidCredentialsException(UnauthorizedException):
    pass
