"""Пакет «Каталог учебных аудиторий»."""

from .catalog import Catalog, ReadOnlyCatalog
from .errors import (
    BadFileError,
    BadVersionError,
    CatalogError,
    DuplicateIdError,
    InvalidRoomError,
    RoomNotFoundError,
)
from .models import Classroom

__all__ = [
    "Catalog",
    "ReadOnlyCatalog",
    "Classroom",
    "CatalogError",
    "InvalidRoomError",
    "DuplicateIdError",
    "RoomNotFoundError",
    "BadFileError",
    "BadVersionError",
]
