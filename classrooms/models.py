from dataclasses import dataclass

from .errors import InvalidRoomError


@dataclass(frozen=True)
class Classroom:
    room_id: str
    name: str
    category: str
    year: int
    capacity: int
    floor: int

    def __post_init__(self):
        if not isinstance(self.room_id, str) or not self.room_id.strip():
            raise InvalidRoomError("неверный id")
        if not isinstance(self.name, str) or not self.name.strip():
            raise InvalidRoomError("неверное название")
        if not isinstance(self.category, str) or not self.category.strip():
            raise InvalidRoomError("неверная категория")
        if not isinstance(self.year, int) or isinstance(self.year, bool):
            raise InvalidRoomError("год должен быть числом")
        if self.year < 1900 or self.year > 2100:
            raise InvalidRoomError("неверный год")
        if not isinstance(self.capacity, int) or isinstance(self.capacity, bool):
            raise InvalidRoomError("мест должно быть числом")
        if self.capacity <= 0:
            raise InvalidRoomError("мест должно быть больше нуля")
        if not isinstance(self.floor, int) or isinstance(self.floor, bool):
            raise InvalidRoomError("этаж должен быть числом")
        if self.floor < -3 or self.floor > 50:
            raise InvalidRoomError("неверный этаж")

    def to_dict(self):
        return {
            "id": self.room_id,
            "name": self.name,
            "category": self.category,
            "year": self.year,
            "capacity": self.capacity,
            "floor": self.floor,
        }

    @staticmethod
    def from_dict(data):
        if not isinstance(data, dict):
            raise InvalidRoomError("запись должна быть объектом")
        try:
            return Classroom(
                room_id=data["id"],
                name=data["name"],
                category=data["category"],
                year=data["year"],
                capacity=data["capacity"],
                floor=data["floor"],
            )
        except KeyError as e:
            raise InvalidRoomError("нет поля " + str(e))
