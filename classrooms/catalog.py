from .errors import DuplicateIdError, InvalidRoomError, RoomNotFoundError
from .models import Classroom


class Catalog:
    def __init__(self):
        self.rooms = {}
        self.by_category = {}

    def add(self, room):
        if not isinstance(room, Classroom):
            raise InvalidRoomError("можно добавить только аудиторию")
        if room.room_id in self.rooms:
            raise DuplicateIdError("аудитория " + room.room_id + " уже есть")
        self.rooms[room.room_id] = room
        key = room.category.strip().lower()
        if key not in self.by_category:
            self.by_category[key] = {}
        self.by_category[key][room.room_id] = room

    def get(self, room_id):
        if room_id not in self.rooms:
            raise RoomNotFoundError("аудитория " + str(room_id) + " не найдена")
        return self.rooms[room_id]

    def remove(self, room_id):
        if room_id not in self.rooms:
            raise RoomNotFoundError("аудитория " + str(room_id) + " не найдена")
        room = self.rooms.pop(room_id)
        key = room.category.strip().lower()
        if key in self.by_category:
            self.by_category[key].pop(room_id, None)
            if not self.by_category[key]:
                del self.by_category[key]
        return room

    def find_by_category(self, category):
        key = category.strip().lower()
        if key == "":
            return []
        if key not in self.by_category:
            return []
        return list(self.by_category[key].values())

    def find_by_name(self, text):
        text = text.strip().lower()
        if text == "":
            return []
        result = []
        for room in self.rooms.values():
            if text in room.name.lower():
                result.append(room)
        return result

    def __len__(self):
        return len(self.rooms)

    def __iter__(self):
        return iter(list(self.rooms.values()))

    def __contains__(self, room_id):
        if not isinstance(room_id, str):
            return False
        return room_id in self.rooms

    def replace_with(self, rooms):
        new_rooms = {}
        new_by_category = {}
        for room in rooms:
            if not isinstance(room, Classroom):
                raise InvalidRoomError("можно добавить только аудиторию")
            if room.room_id in new_rooms:
                raise DuplicateIdError("аудитория " + room.room_id + " уже есть")
            new_rooms[room.room_id] = room
            key = room.category.strip().lower()
            if key not in new_by_category:
                new_by_category[key] = {}
            new_by_category[key][room.room_id] = room
        self.rooms = new_rooms
        self.by_category = new_by_category

    def read_only_view(self):
        return ReadOnlyCatalog(self)


class ReadOnlyCatalog:
    def __init__(self, catalog):
        self.catalog = catalog

    def get(self, room_id):
        return self.catalog.get(room_id)

    def find_by_category(self, category):
        return self.catalog.find_by_category(category)

    def find_by_name(self, text):
        return self.catalog.find_by_name(text)

    def __len__(self):
        return len(self.catalog)

    def __iter__(self):
        return iter(self.catalog)

    def __contains__(self, room_id):
        return room_id in self.catalog

    def add(self, room):
        raise TypeError("каталог только для чтения")

    def remove(self, room_id):
        raise TypeError("каталог только для чтения")
