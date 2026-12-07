"""Аудитория — одна запись каталога."""

from dataclasses import dataclass
from typing import Any

from .errors import InvalidRoomError

MIN_YEAR = 1900
MAX_YEAR = 2100


@dataclass(frozen=True)
class Classroom:
    """Учебная аудитория. Объект нельзя изменить после создания.

    Поля варианта: capacity (сколько мест) и floor (этаж).
    """

    room_id: str
    name: str
    category: str
    year: int
    capacity: int
    floor: int

    def __post_init__(self) -> None:
        # Проверки вызываются самим dataclass сразу после создания полей.
        for field_name in ("room_id", "name", "category"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise InvalidRoomError(f"поле {field_name} должно быть непустой строкой")

        if not isinstance(self.year, int) or isinstance(self.year, bool):
            raise InvalidRoomError("year должен быть целым числом")
        if not MIN_YEAR <= self.year <= MAX_YEAR:
            raise InvalidRoomError(f"year должен быть от {MIN_YEAR} до {MAX_YEAR}")

        if not isinstance(self.capacity, int) or isinstance(self.capacity, bool):
            raise InvalidRoomError("capacity должен быть целым числом")
        if self.capacity <= 0:
            raise InvalidRoomError("capacity должен быть больше нуля")

        if not isinstance(self.floor, int) or isinstance(self.floor, bool):
            raise InvalidRoomError("floor должен быть целым числом")
        if not -3 <= self.floor <= 50:
            raise InvalidRoomError("floor должен быть от -3 до 50")

    def to_dict(self) -> dict[str, Any]:
        """Словарь для записи в JSON."""
        return {
            "id": self.room_id,
            "name": self.name,
            "category": self.category,
            "year": self.year,
            "capacity": self.capacity,
            "floor": self.floor,
        }

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "Classroom":
        """Собрать аудиторию из словаря. Плохие данные → InvalidRoomError."""
        if not isinstance(data, dict):
            raise InvalidRoomError("запись аудитории должна быть объектом")

        try:
            return Classroom(
                room_id=data["id"],
                name=data["name"],
                category=data["category"],
                year=data["year"],
                capacity=data["capacity"],
                floor=data["floor"],
            )
        except KeyError as error:
            raise InvalidRoomError(f"в записи нет поля {error.args[0]}") from error
