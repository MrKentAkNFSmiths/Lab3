"""Чтение и запись каталога в JSON.

Файл выглядит так:

{
  "format_version": 2,
  "rooms": [
    {"id": "A-101", "name": "Лекционная 101", "category": "лекционная",
     "year": 1985, "capacity": 120, "floor": 2}
  ]
}

format_version — версия контракта: меняется, когда меняется набор полей.
"""

import json
from pathlib import Path

from .catalog import Catalog
from .errors import BadFileError, BadVersionError, InvalidRoomError
from .models import Classroom

FORMAT_VERSION = 2


def dumps(catalog: Catalog) -> str:
    """Каталог → строка JSON."""
    document = {
        "format_version": FORMAT_VERSION,
        "rooms": [room.to_dict() for room in catalog],
    }
    return json.dumps(document, ensure_ascii=False, indent=2)


def save(catalog: Catalog, path: str) -> None:
    """Записать каталог в файл."""
    Path(path).write_text(dumps(catalog), encoding="utf-8")


def loads(text: str) -> Catalog:
    """Строка JSON → каталог."""
    try:
        document = json.loads(text)
    except json.JSONDecodeError as error:
        raise BadFileError(f"файл повреждён: {error}") from error

    rooms = _read_document(document)
    catalog = Catalog()
    catalog.replace_with(rooms)
    return catalog


def load(path: str) -> Catalog:
    """Прочитать каталог из файла."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as error:
        raise BadFileError(f"не удалось прочитать {path}: {error}") from error
    return loads(text)


def load_into(catalog: Catalog, path: str) -> None:
    """Загрузить файл в существующий каталог.

    Сначала файл полностью проверяется, и только потом каталог меняется.
    Если в файле ошибка, старый каталог остаётся как был.
    """
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as error:
        raise BadFileError(f"не удалось прочитать {path}: {error}") from error

    rooms = _read_document(_to_json(text))
    catalog.replace_with(rooms)


def _to_json(text: str):
    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        raise BadFileError(f"файл повреждён: {error}") from error


def _read_document(document) -> list[Classroom]:
    """Проверить документ и вернуть список аудиторий."""
    if not isinstance(document, dict):
        raise BadFileError("в корне файла должен быть объект")

    version = document.get("format_version")
    if not isinstance(version, int) or isinstance(version, bool):
        raise BadFileError("нет поля format_version")
    if version not in (1, FORMAT_VERSION):
        raise BadVersionError(f"версия формата {version} не поддерживается")

    raw_rooms = document.get("rooms")
    if not isinstance(raw_rooms, list):
        raise BadFileError("нет списка rooms")

    rooms = []
    for number, raw in enumerate(raw_rooms, start=1):
        try:
            if version == 1:
                raw = _fix_v1(raw)
            rooms.append(Classroom.from_dict(raw))
        except InvalidRoomError as error:
            raise BadFileError(f"ошибка в записи {number}: {error}") from error
    return rooms


def _fix_v1(raw):
    """В версии 1 год записывался строкой — превращаем в число."""
    if not isinstance(raw, dict):
        raise BadFileError("запись должна быть объектом")
    fixed = dict(raw)
    year = fixed.get("year")
    if isinstance(year, str) and year.isdigit():
        fixed["year"] = int(year)
    return fixed
