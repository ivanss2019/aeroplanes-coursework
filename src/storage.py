"""Хранение информации о самолётах."""

import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Iterable, List, Union

from src.aeroplane import Aeroplane


class StorageError(Exception):
    """Файл с данными не читается или не записывается."""


class BaseStorage(ABC):
    """Интерфейс хранилища: файл, а в будущем база данных."""

    @abstractmethod
    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавить самолёт."""

    @abstractmethod
    def add_aeroplanes(self, aeroplanes: Iterable[Aeroplane]) -> None:
        """Добавить несколько самолётов."""

    @abstractmethod
    def get_aeroplanes(self, **criteria: Any) -> List[Aeroplane]:
        """Получить самолёты по критериям."""

    @abstractmethod
    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удалить самолёт."""


class JSONSaver(BaseStorage):
    """Хранилище в JSON-файле."""

    def __init__(self, filename: Union[str, Path] = "data/aeroplanes.json") -> None:
        self.__path = Path(filename)

    def __read(self) -> List[Aeroplane]:
        if not self.__path.exists():
            return []
        try:
            text = self.__path.read_text(encoding="utf-8")
            if not text.strip():
                return []
            return [Aeroplane.from_dict(item) for item in json.loads(text)]
        except (OSError, ValueError, TypeError) as error:
            # Повреждённый файл не перезаписываем, чтобы не потерять данные.
            raise StorageError(f"Не удалось прочитать файл: {error}") from error

    def __write(self, aeroplanes: Iterable[Aeroplane]) -> None:
        data = [aeroplane.to_dict() for aeroplane in aeroplanes]
        try:
            self.__path.parent.mkdir(parents=True, exist_ok=True)
            self.__path.write_text(
                json.dumps(data, ensure_ascii=False, indent=4), encoding="utf-8"
            )
        except OSError as error:
            raise StorageError(f"Не удалось записать файл: {error}") from error

    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        self.add_aeroplanes([aeroplane])

    def add_aeroplanes(self, aeroplanes: Iterable[Aeroplane]) -> None:
        """Повторно добавленный самолёт обновляется, а не дублируется."""
        stored = {item.key: item for item in self.__read()}
        stored.update({item.key: item for item in aeroplanes})
        self.__write(stored.values())

    def get_aeroplanes(self, **criteria: Any) -> List[Aeroplane]:
        """Критерии: callsign, origin_country, min_altitude, max_altitude."""
        unknown = set(criteria) - {
            "callsign",
            "origin_country",
            "min_altitude",
            "max_altitude",
        }
        if unknown:
            raise ValueError(f"Неизвестные критерии: {', '.join(sorted(unknown))}")
        result = self.__read()
        for name in ("callsign", "origin_country"):
            if name in criteria:
                value = criteria[name].strip().lower()
                result = [a for a in result if getattr(a, name).lower() == value]
        if "min_altitude" in criteria:
            result = [a for a in result if a.altitude >= criteria["min_altitude"]]
        if "max_altitude" in criteria:
            result = [a for a in result if a.altitude <= criteria["max_altitude"]]
        return result

    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        self.__write(item for item in self.__read() if item.key != aeroplane.key)
