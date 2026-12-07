import json

from .catalog import Catalog
from .errors import BadFileError, BadVersionError, InvalidRoomError
from .models import Classroom

FORMAT_VERSION = 2


def dumps(catalog):
    document = {
        "format_version": FORMAT_VERSION,
        "rooms": [room.to_dict() for room in catalog],
    }
    return json.dumps(document, ensure_ascii=False, indent=2)


def save(catalog, path):
    with open(path, "w", encoding="utf-8") as f:
        f.write(dumps(catalog))


def loads(text):
    try:
        document = json.loads(text)
    except json.JSONDecodeError:
        raise BadFileError("файл повреждён")
    rooms = read_document(document)
    catalog = Catalog()
    catalog.replace_with(rooms)
    return catalog


def load(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except OSError:
        raise BadFileError("не удалось прочитать " + str(path))
    return loads(text)


def load_into(catalog, path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except OSError:
        raise BadFileError("не удалось прочитать " + str(path))
    try:
        document = json.loads(text)
    except json.JSONDecodeError:
        raise BadFileError("файл повреждён")
    rooms = read_document(document)
    catalog.replace_with(rooms)


def read_document(document):
    if not isinstance(document, dict):
        raise BadFileError("в корне должен быть объект")

    version = document.get("format_version")
    if not isinstance(version, int) or isinstance(version, bool):
        raise BadFileError("нет поля format_version")
    if version != 1 and version != FORMAT_VERSION:
        raise BadVersionError("версия " + str(version) + " не поддерживается")

    raw = document.get("rooms")
    if not isinstance(raw, list):
        raise BadFileError("нет списка rooms")

    rooms = []
    number = 0
    for item in raw:
        number = number + 1
        if version == 1:
            item = fix_v1(item)
        try:
            rooms.append(Classroom.from_dict(item))
        except InvalidRoomError:
            raise BadFileError("ошибка в записи " + str(number))
    return rooms


def fix_v1(item):
    if not isinstance(item, dict):
        raise BadFileError("запись должна быть объектом")
    item = dict(item)
    if isinstance(item.get("year"), str) and item["year"].isdigit():
        item["year"] = int(item["year"])
    return item
