"""Ошибки каталога аудиторий.

Все ошибки — наследники CatalogError, чтобы в CLI можно было ловить их одним
блоком except CatalogError.
"""


class CatalogError(Exception):
    """Общая ошибка каталога."""


class InvalidRoomError(CatalogError):
    """Аудитория не прошла проверку полей."""


class DuplicateIdError(CatalogError):
    """Аудитория с таким ID уже есть."""


class RoomNotFoundError(CatalogError):
    """Аудитории с таким ID нет."""


class BadFileError(CatalogError):
    """Файл не читается или в нём неверная структура."""


class BadVersionError(CatalogError):
    """Версия формата файла не поддерживается."""
