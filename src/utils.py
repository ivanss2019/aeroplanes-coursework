"""Фильтрация, сортировка и вывод самолётов."""

from typing import List

from src.aeroplane import Aeroplane


def filter_aeroplanes(
    aeroplanes: List[Aeroplane], countries: List[str]
) -> List[Aeroplane]:
    """Отобрать по странам регистрации; пустой список — без фильтра."""
    wanted = {country.strip().lower() for country in countries if country.strip()}
    if not wanted:
        return list(aeroplanes)
    return [a for a in aeroplanes if a.origin_country.lower() in wanted]


def get_aeroplanes_by_altitude(
    aeroplanes: List[Aeroplane], altitude_range: str
) -> List[Aeroplane]:
    """Отобрать по диапазону вида «1000 - 12000»; пустая строка — все."""
    if not altitude_range.strip():
        return list(aeroplanes)
    try:
        low, high = (float(part) for part in altitude_range.split("-"))
    except ValueError as error:
        raise ValueError("Диапазон задаётся так: 1000 - 12000") from error
    if low > high:
        raise ValueError("Нижняя граница больше верхней")
    return [a for a in aeroplanes if low <= a.altitude <= high]


def sort_aeroplanes(aeroplanes: List[Aeroplane]) -> List[Aeroplane]:
    """Сортировать по высоте по убыванию."""
    return sorted(aeroplanes, reverse=True)


def get_top_aeroplanes(aeroplanes: List[Aeroplane], top_n: int) -> List[Aeroplane]:
    if top_n <= 0:
        raise ValueError("Количество должно быть больше нуля")
    return aeroplanes[:top_n]


def get_fastest_aeroplane(aeroplanes: List[Aeroplane]) -> Aeroplane:
    if not aeroplanes:
        raise ValueError("Список самолётов пуст")
    fastest = aeroplanes[0]
    for aeroplane in aeroplanes[1:]:
        if aeroplane.is_faster_than(fastest):
            fastest = aeroplane
    return fastest


def print_aeroplanes(aeroplanes: List[Aeroplane]) -> None:
    if not aeroplanes:
        print("Самолёты не найдены")
        return
    for number, aeroplane in enumerate(aeroplanes, 1):
        print(f"{number}. {aeroplane}")
