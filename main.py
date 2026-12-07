"""Командная строка каталога аудиторий.

Примеры:

    python3 main.py add --id A-101 --name "Лекционная 101" --category лекционная \
        --year 1985 --capacity 120 --floor 2
    python3 main.py list
    python3 main.py get --id A-101
    python3 main.py find --category лаборатория
    python3 main.py find --name 101
    python3 main.py remove --id A-101
    python3 main.py save --file rooms.json
    python3 main.py load --file rooms.json
"""

import argparse
import os
import sys

from classrooms import Catalog, Classroom, CatalogError
from classrooms.storage import load, save

DEFAULT_FILE = "rooms.json"


def open_catalog(path: str) -> Catalog:
    """Загрузить каталог из файла, если файл есть."""
    if os.path.exists(path):
        return load(path)
    return Catalog()


def print_rooms(rooms) -> None:
    if not rooms:
        print("ничего не найдено")
        return
    print(f"{'ID':<8} {'Название':<28} {'Категория':<16} {'Год':<6} {'Мест':<6} {'Этаж'}")
    for room in rooms:
        print(
            f"{room.room_id:<8} {room.name:<28} {room.category:<16} "
            f"{room.year:<6} {room.capacity:<6} {room.floor}"
        )
    print(f"всего: {len(rooms)}")


def cmd_add(args) -> None:
    catalog = open_catalog(args.file)
    room = Classroom(
        room_id=args.id,
        name=args.name,
        category=args.category,
        year=args.year,
        capacity=args.capacity,
        floor=args.floor,
    )
    catalog.add(room)
    save(catalog, args.file)
    print(f"добавлено: {room.room_id} — {room.name}")


def cmd_list(args) -> None:
    print_rooms(list(open_catalog(args.file)))


def cmd_get(args) -> None:
    catalog = open_catalog(args.file)
    print_rooms([catalog.get(args.id)])


def cmd_remove(args) -> None:
    catalog = open_catalog(args.file)
    room = catalog.remove(args.id)
    save(catalog, args.file)
    print(f"удалено: {room.room_id} — {room.name}")


def cmd_find(args) -> None:
    catalog = open_catalog(args.file)
    if args.category:
        print_rooms(catalog.find_by_category(args.category))
    else:
        print_rooms(catalog.find_by_name(args.name))


def cmd_save(args) -> None:
    save(open_catalog(args.file), args.file)
    print(f"сохранено в {args.file}")


def cmd_load(args) -> None:
    catalog = load(args.file)
    print(f"загружено из {args.file}")
    print_rooms(list(catalog))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Каталог учебных аудиторий")
    parser.add_argument("--file", default=DEFAULT_FILE, help="файл каталога")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="добавить аудиторию")
    add.add_argument("--id", required=True)
    add.add_argument("--name", required=True)
    add.add_argument("--category", required=True)
    add.add_argument("--year", type=int, required=True)
    add.add_argument("--capacity", type=int, required=True)
    add.add_argument("--floor", type=int, required=True)
    add.set_defaults(func=cmd_add)

    listing = sub.add_parser("list", help="показать все")
    listing.set_defaults(func=cmd_list)

    get = sub.add_parser("get", help="показать по ID")
    get.add_argument("--id", required=True)
    get.set_defaults(func=cmd_get)

    remove = sub.add_parser("remove", help="удалить по ID")
    remove.add_argument("--id", required=True)
    remove.set_defaults(func=cmd_remove)

    find = sub.add_parser("find", help="поиск по категории или названию")
    find.add_argument("--category")
    find.add_argument("--name")
    find.set_defaults(func=cmd_find)

    save_cmd = sub.add_parser("save", help="сохранить в файл")
    save_cmd.set_defaults(func=cmd_save)

    load_cmd = sub.add_parser("load", help="загрузить из файла")
    load_cmd.set_defaults(func=cmd_load)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "find" and not args.category and not args.name:
        parser.error("укажите --category или --name")

    try:
        args.func(args)
    except CatalogError as error:
        print(f"ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
