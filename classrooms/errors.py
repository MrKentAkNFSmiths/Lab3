class CatalogError(Exception):
    pass


class InvalidRoomError(CatalogError):
    pass


class DuplicateIdError(CatalogError):
    pass


class RoomNotFoundError(CatalogError):
    pass


class BadFileError(CatalogError):
    pass


class BadVersionError(CatalogError):
    pass
