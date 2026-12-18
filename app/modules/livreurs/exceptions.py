from app.core.exceptions import ConflictException, NotFoundException


class LivreurNotFound(NotFoundException):
    pass


class LivreurConflict(ConflictException):
    pass
