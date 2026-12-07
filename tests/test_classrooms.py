import json

import pytest

from classrooms import (
    BadFileError,
    BadVersionError,
    Catalog,
    Classroom,
    DuplicateIdError,
    InvalidRoomError,
    RoomNotFoundError,
)
from classrooms.storage import dumps, load, load_into, save


def make_room(room_id="A-101", **changes):
    data = {
        "room_id": room_id,
        "name": "Лекционная 101",
        "category": "лекционная",
        "year": 1985,
        "capacity": 120,
        "floor": 2,
    }
    data.update(changes)
    return Classroom(**data)


def test_valid_room():
    room = make_room()
    assert room.room_id == "A-101"
    assert room.capacity == 120


@pytest.mark.parametrize(
    "field,value",
    [
        ("room_id", ""),
        ("name", "   "),
        ("category", ""),
        ("year", 1800),
        ("year", 2200),
        ("year", "1985"),
        ("capacity", 0),
        ("capacity", -10),
        ("floor", -10),
        ("floor", 100),
    ],
)
def test_invalid_room(field, value):
    with pytest.raises(InvalidRoomError):
        make_room(**{field: value})


def test_room_cannot_be_changed():
    with pytest.raises(AttributeError):
        make_room().name = "другое"


def test_add_get_remove():
    catalog = Catalog()
    room = make_room()
    catalog.add(room)
    assert catalog.get("A-101") is room
    assert len(catalog) == 1
    assert catalog.remove("A-101") is room
    assert len(catalog) == 0


def test_get_missing():
    with pytest.raises(RoomNotFoundError):
        Catalog().get("нет")


def test_remove_missing():
    with pytest.raises(RoomNotFoundError):
        Catalog().remove("нет")


def test_duplicate_id():
    catalog = Catalog()
    catalog.add(make_room())
    with pytest.raises(DuplicateIdError):
        catalog.add(make_room(name="Другая"))


def test_add_not_a_room():
    with pytest.raises(InvalidRoomError):
        Catalog().add("A-101")


def test_find_by_category_ignores_case():
    catalog = Catalog()
    catalog.add(make_room("A-101", category="Лекционная"))
    catalog.add(make_room("B-202", category="лаборатория"))
    catalog.add(make_room("C-303", category="ЛЕКЦИОННАЯ"))
    found = catalog.find_by_category("лекционная")
    assert [room.room_id for room in found] == ["A-101", "C-303"]


def test_find_by_name_ignores_case():
    catalog = Catalog()
    catalog.add(make_room("A-101", name="Лекционная 101"))
    catalog.add(make_room("B-202", name="Лаборатория физики"))
    assert [room.room_id for room in catalog.find_by_name("ФИЗИКИ")] == ["B-202"]


def test_find_returns_new_list():
    catalog = Catalog()
    catalog.add(make_room())
    result = catalog.find_by_category("лекционная")
    result.clear()
    assert len(catalog) == 1


def test_iteration_order():
    catalog = Catalog()
    catalog.add(make_room("C-3"))
    catalog.add(make_room("A-1"))
    catalog.add(make_room("B-2"))
    assert [room.room_id for room in catalog] == ["C-3", "A-1", "B-2"]
    assert [room.room_id for room in catalog] == ["C-3", "A-1", "B-2"]


def test_contains_and_len():
    catalog = Catalog()
    catalog.add(make_room("A-101"))
    assert "A-101" in catalog
    assert "B-202" not in catalog
    assert 5 not in catalog
    assert len(catalog) == 1


def test_save_and_load(tmp_path):
    catalog = Catalog()
    catalog.add(make_room("A-101"))
    catalog.add(make_room("B-202", name="Лаборатория", category="лаборатория", capacity=30, floor=1))
    path = tmp_path / "rooms.json"
    save(catalog, str(path))
    loaded = load(str(path))
    assert len(loaded) == 2
    assert [room.room_id for room in loaded] == ["A-101", "B-202"]
    assert loaded.get("B-202").capacity == 30


def test_format_version_in_file():
    catalog = Catalog()
    catalog.add(make_room())
    document = json.loads(dumps(catalog))
    assert document["format_version"] == 2


def test_broken_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{это не json", encoding="utf-8")
    with pytest.raises(BadFileError):
        load(str(path))


def test_unknown_version(tmp_path):
    path = tmp_path / "v99.json"
    path.write_text(json.dumps({"format_version": 99, "rooms": []}), encoding="utf-8")
    with pytest.raises(BadVersionError):
        load(str(path))


def test_missing_file(tmp_path):
    with pytest.raises(BadFileError):
        load(str(tmp_path / "нет.json"))


def test_load_into_keeps_catalog_on_error(tmp_path):
    catalog = Catalog()
    catalog.add(make_room("OLD-1", name="Старая"))
    document = {
        "format_version": 2,
        "rooms": [
            {
                "id": "NEW-1",
                "name": "Новая",
                "category": "лекционная",
                "year": 2000,
                "capacity": 50,
                "floor": 1,
            },
            {
                "id": "NEW-2",
                "name": "",
                "category": "лекционная",
                "year": 2000,
                "capacity": 50,
                "floor": 1,
            },
        ],
    }
    path = tmp_path / "half.json"
    path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(BadFileError):
        load_into(catalog, str(path))
    assert [room.room_id for room in catalog] == ["OLD-1"]


def test_migration_v1(tmp_path):
    document = {
        "format_version": 1,
        "rooms": [
            {
                "id": "A-101",
                "name": "Лекционная",
                "category": "лекционная",
                "year": "1985",
                "capacity": 120,
                "floor": 2,
            }
        ],
    }
    path = tmp_path / "v1.json"
    path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    loaded = load(str(path))
    assert loaded.get("A-101").year == 1985


def test_read_only_view():
    catalog = Catalog()
    catalog.add(make_room())
    view = catalog.read_only_view()
    assert len(view) == 1
    assert view.get("A-101").room_id == "A-101"
    with pytest.raises(TypeError):
        view.add(make_room("B-202"))
    with pytest.raises(TypeError):
        view.remove("A-101")
