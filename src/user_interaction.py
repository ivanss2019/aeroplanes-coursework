"""Диалог с пользователем в консоли."""

from typing import List, Optional

from src.aeroplane import Aeroplane
from src.api import AeroplanesAPI, APIError, BaseAPI
from src.storage import BaseStorage, JSONSaver, StorageError
from src.utils import (
    filter_aeroplanes,
    get_aeroplanes_by_altitude,
    get_fastest_aeroplane,
    get_top_aeroplanes,
    print_aeroplanes,
    sort_aeroplanes,
)


def ask_top_n() -> int:
    while True:
        try:
            value = int(input("Сколько самолётов вывести в топе по высоте: "))
            if value > 0:
                return value
        except ValueError:
            pass
        print("Введите целое число больше нуля")


def ask_altitude(aeroplanes: List[Aeroplane]) -> List[Aeroplane]:
    while True:
        text = input("Диапазон высот, м (например 1000 - 12000, Enter — все): ")
        try:
            return get_aeroplanes_by_altitude(aeroplanes, text)
        except ValueError as error:
            print(error)


def user_interaction(
    api: Optional[BaseAPI] = None, storage: Optional[BaseStorage] = None
) -> None:
    api = api or AeroplanesAPI()
    storage = storage or JSONSaver()

    country = input("Введите название страны на английском: ")
    try:
        aeroplanes = Aeroplane.cast_to_object_list(api.get_aeroplanes(country))
    except (APIError, ValueError) as error:
        print(error)
        return
    if not aeroplanes:
        print("Самолётов в этом воздушном пространстве сейчас нет")
        return
    print(f"Получено самолётов: {len(aeroplanes)}")

    top_n = ask_top_n()
    countries = input("Страны регистрации через запятую (Enter — все): ").split(",")
    selected = ask_altitude(filter_aeroplanes(aeroplanes, countries))
    print_aeroplanes(get_top_aeroplanes(sort_aeroplanes(selected), top_n))
    if selected:
        print(f"Самый быстрый: {get_fastest_aeroplane(selected)}")

    try:
        storage.add_aeroplanes(aeroplanes)
        print("Данные сохранены в файл")
        callsign = input("Позывной для удаления из файла (Enter — пропустить): ")
        if callsign.strip():
            found = storage.get_aeroplanes(callsign=callsign)
            for aeroplane in found:
                storage.delete_aeroplane(aeroplane)
            print(f"Удалено записей: {len(found)}")
    except StorageError as error:
        print(error)
