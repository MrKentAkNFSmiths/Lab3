import argparse
import os
import sys

from classrooms import Catalog, CatalogError, Classroom
from classrooms.storage import load, save

FILE = "rooms.json"


def open_catalog(path):
    if os.path.exists(path):
        return load(path)
    return Catalog()


def show(rooms):
    if not rooms:
        print("ничего не найдено")
        return
    print("ID       Название                     Категория        Год    Мест   Этаж")
    for room in rooms:
        print(
            room.room_id.ljust(8)
            + " "
            + room.name.ljust(28)
            + " "
            + room.category.ljust(16)
            + " "
            + str(room.year).ljust(6)
            + " "
            + str(room.capacity).ljust(6)
            + " "
            + str(room.floor)
        )
    print("всего: " + str(len(rooms)))


def do_add(args):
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
    print("добавлено: " + room.room_id + " - " + room.name)


def do_list(args):
    show(list(open_catalog(args.file)))


def do_get(args):
    catalog = open_catalog(args.file)
    show([catalog.get(args.id)])


def do_remove(args):
    catalog = open_catalog(args.file)
    room = catalog.remove(args.id)
    save(catalog, args.file)
    print("удалено: " + room.room_id + " - " + room.name)


def do_find(args):
    catalog = open_catalog(args.file)
    if args.category:
        show(catalog.find_by_category(args.category))
    else:
        show(catalog.find_by_name(args.name))


def do_save(args):
    save(open_catalog(args.file), args.file)
    print("сохранено в " + args.file)


def do_load(args):
    catalog = load(args.file)
    print("загружено из " + args.file)
    show(list(catalog))


def make_parser():
    parser = argparse.ArgumentParser(description="Каталог учебных аудиторий")
    parser.add_argument("--file", default=FILE, help="файл каталога")
    sub = parser.add_subparsers(dest="command")

    add = sub.add_parser("add")
    add.add_argument("--id", required=True)
    add.add_argument("--name", required=True)
    add.add_argument("--category", required=True)
    add.add_argument("--year", type=int, required=True)
    add.add_argument("--capacity", type=int, required=True)
    add.add_argument("--floor", type=int, required=True)
    add.set_defaults(func=do_add)

    listing = sub.add_parser("list")
    listing.set_defaults(func=do_list)

    get = sub.add_parser("get")
    get.add_argument("--id", required=True)
    get.set_defaults(func=do_get)

    remove = sub.add_parser("remove")
    remove.add_argument("--id", required=True)
    remove.set_defaults(func=do_remove)

    find = sub.add_parser("find")
    find.add_argument("--category")
    find.add_argument("--name")
    find.set_defaults(func=do_find)

    save_cmd = sub.add_parser("save")
    save_cmd.set_defaults(func=do_save)

    load_cmd = sub.add_parser("load")
    load_cmd.set_defaults(func=do_load)

    return parser


def main():
    parser = make_parser()
    args = parser.parse_args()

    if not hasattr(args, "func"):
        parser.print_help()
        return 0

    if args.command == "find" and not args.category and not args.name:
        print("укажите --category или --name")
        return 1

    try:
        args.func(args)
    except CatalogError as e:
        print("ошибка: " + str(e))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
