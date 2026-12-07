"""Каталог аудиторий: словарь по ID и индекс по категории."""

from typing import Iterator

from .errors import DuplicateIdError, InvalidRoomError, RoomNotFoundError
from .models import Classroom


class Catalog:
    """Каталог аудиторий.

    Порядок обхода — порядок добавления (так работает обычный dict в Python).
    """

    def __init__(self) -> None:
        self._rooms: dict[str, Classroom] = {}
        self._by_category: dict[str, dict[str, Classroom]] = {}

    # --- добавление и получение -------------------------------------------
    def add(self, room: Classroom) -> None:
        if not isinstance(room, Classroom):
            raise InvalidRoomError("каталог принимает только Classroom")
        if room.room_id in self._rooms:
            raise DuplicateIdError(f"аудитория {room.room_id} уже есть")

        self._rooms[room.room_id] = room
        key = room.category.strip().lower()
        self._by_category.setdefault(key, {})[room.room_id] = room

    def get(self, room_id: str) -> Classroom:
        """Получить аудиторию по ID. Работает за O(1), без перебора."""
        if room_id not in self._rooms:
            raise RoomNotFoundError(f"аудитория {room_id} не найдена")
        return self._rooms[room_id]

    def remove(self, room_id: str) -> Classroom:
        if room_id not in self._rooms:
            raise RoomNotFoundError(f"аудитория {room_id} не найдена")

        room = self._rooms.pop(room_id)
        key = room.category.strip().lower()
        bucket = self._by_category.get(key, {})
        bucket.pop(room_id, None)
        if not bucket:
            self._by_category.pop(key, None)
        return room

    # --- поиск -------------------------------------------------------------
    def find_by_category(self, category: str) -> list[Classroom]:
        """Все аудитории категории. Регистр не важен. Возвращает новый список."""
        key = category.strip().lower()
        if not key:
            return []
        return list(self._by_category.get(key, {}).values())

    def find_by_name(self, query: str) -> list[Classroom]:
        """Аудитории, в названии которых есть подстрока. Регистр не важен."""
        text = query.strip().lower()
        if not text:
            return []
        result = []
        for room in self._rooms.values():
            if text in room.name.lower():
                result.append(room)
        return result

    # --- протоколы ---------------------------------------------------------
    def __len__(self) -> int:
        return len(self._rooms)

    def __iter__(self) -> Iterator[Classroom]:
        # Копия списка: изменение каталога во время обхода не сломает цикл.
        return iter(list(self._rooms.values()))

    def __contains__(self, room_id: object) -> bool:
        return isinstance(room_id, str) and room_id in self._rooms

    # --- замена содержимого (нужна загрузке из файла) ----------------------
    def replace_with(self, rooms: list[Classroom]) -> None:
        """Заменить всё содержимое. Сначала проверяем, потом меняем."""
        new_rooms: dict[str, Classroom] = {}
        new_by_category: dict[str, dict[str, Classroom]] = {}

        for room in rooms:
            if not isinstance(room, Classroom):
                raise InvalidRoomError("каталог принимает только Classroom")
            if room.room_id in new_rooms:
                raise DuplicateIdError(f"аудитория {room.room_id} уже есть")
            new_rooms[room.room_id] = room
            key = room.category.strip().lower()
            new_by_category.setdefault(key, {})[room.room_id] = room

        self._rooms = new_rooms
        self._by_category = new_by_category

    def read_only_view(self) -> "ReadOnlyCatalog":
        return ReadOnlyCatalog(self)


class ReadOnlyCatalog:
    """Только чтение: методы add/remove запрещены."""

    def __init__(self, catalog: Catalog) -> None:
        self._catalog = catalog

    def get(self, room_id: str) -> Classroom:
        return self._catalog.get(room_id)

    def find_by_category(self, category: str) -> list[Classroom]:
        return self._catalog.find_by_category(category)

    def find_by_name(self, query: str) -> list[Classroom]:
        return self._catalog.find_by_name(query)

    def __len__(self) -> int:
        return len(self._catalog)

    def __iter__(self) -> Iterator[Classroom]:
        return iter(self._catalog)

    def __contains__(self, room_id: object) -> bool:
        return room_id in self._catalog

    def add(self, room: Classroom) -> None:
        raise TypeError("это представление только для чтения")

    def remove(self, room_id: str) -> Classroom:
        raise TypeError("это представление только для чтения")
