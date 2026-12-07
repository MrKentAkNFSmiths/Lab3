"""Тесты каталога учебных аудиторий."""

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
from classrooms.storage import FORMAT_VERSION, dumps, load, load_into, save


def room(room_id="A-101", **changes):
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


# --- модель ---------------------------------------------------------------
def test_valid_room():
    r = room()
    assert r.room_id == "A-101"
    assert r.capacity == 120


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
        room(**{field: value})


def test_room_cannot_be_changed():
    with pytest.raises(Exception):
        room().name = "другое"


# --- каталог --------------------------------------------------------------
def test_add_get_remove():
    c = Catalog()
    r = room()
    c.add(r)
    assert c.get("A-101") is r
    assert len(c) == 1
    assert c.remove("A-101") is r
    assert len(c) == 0


def test_get_missing():
    with pytest.raises(RoomNotFoundError):
        Catalog().get("нет")


def test_remove_missing():
    with pytest.raises(RoomNotFoundError):
        Catalog().remove("нет")


def test_duplicate_id():
    c = Catalog()
    c.add(room())
    with pytest.raises(DuplicateIdError):
        c.add(room(name="Другая"))


def test_add_not_a_room():
    with pytest.raises(InvalidRoomError):
        Catalog().add("A-101")


# --- поиск ----------------------------------------------------------------
def test_find_by_category_ignores_case():
    c = Catalog()
    c.add(room("A-101", category="Лекционная"))
    c.add(room("B-202", category="лаборатория"))
    c.add(room("C-303", category="ЛЕКЦИОННАЯ"))

    found = c.find_by_category("лекционная")
    assert [r.room_id for r in found] == ["A-101", "C-303"]


def test_find_by_name_ignores_case():
    c = Catalog()
    c.add(room("A-101", name="Лекционная 101"))
    c.add(room("B-202", name="Лаборатория физики"))
    assert [r.room_id for r in c.find_by_name("ФИЗИКИ")] == ["B-202"]


def test_find_returns_new_list():
    c = Catalog()
    c.add(room())
    result = c.find_by_category("лекционная")
    result.clear()
    assert len(c) == 1


# --- протоколы ------------------------------------------------------------
def test_iteration_order():
    c = Catalog()
    for room_id in ("C-3", "A-1", "B-2"):
        c.add(room(room_id))
    assert [r.room_id for r in c] == ["C-3", "A-1", "B-2"]
    assert [r.room_id for r in c] == ["C-3", "A-1", "B-2"]


def test_contains_and_len():
    c = Catalog()
    c.add(room("A-101"))
    assert "A-101" in c
    assert "B-202" not in c
    assert 5 not in c
    assert len(c) == 1


# --- файлы ----------------------------------------------------------------
def test_save_and_load(tmp_path):
    c = Catalog()
    c.add(room("A-101"))
    c.add(room("B-202", name="Лаборатория", category="лаборатория", capacity=30, floor=1))

    path = tmp_path / "rooms.json"
    save(c, str(path))
    loaded = load(str(path))

    assert len(loaded) == 2
    assert [r.room_id for r in loaded] == ["A-101", "B-202"]
    assert loaded.get("B-202").capacity == 30


def test_format_version_in_file():
    c = Catalog()
    c.add(room())
    document = json.loads(dumps(c))
    assert document["format_version"] == FORMAT_VERSION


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
    c = Catalog()
    c.add(room("OLD-1", name="Старая"))

    path = tmp_path / "half.json"
    document = {
        "format_version": 2,
        "rooms": [
            {"id": "NEW-1", "name": "Новая", "category": "лекционная",
             "year": 2000, "capacity": 50, "floor": 1},
            {"id": "NEW-2", "name": "", "category": "лекционная",
             "year": 2000, "capacity": 50, "floor": 1},
        ],
    }
    path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")

    with pytest.raises(BadFileError):
        load_into(c, str(path))

    assert [r.room_id for r in c] == ["OLD-1"]


def test_migration_v1(tmp_path):
    path = tmp_path / "v1.json"
    document = {
        "format_version": 1,
        "rooms": [
            {"id": "A-101", "name": "Лекционная", "category": "лекционная",
             "year": "1985", "capacity": 120, "floor": 2}
        ],
    }
    path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")

    loaded = load(str(path))
    assert loaded.get("A-101").year == 1985


# --- только чтение --------------------------------------------------------
def test_read_only_view():
    c = Catalog()
    c.add(room())
    view = c.read_only_view()

    assert len(view) == 1
    assert view.get("A-101").room_id == "A-101"
    with pytest.raises(TypeError):
        view.add(room("B-202"))
    with pytest.raises(TypeError):
        view.remove("A-101")
