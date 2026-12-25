"""Получение координат стран и данных о самолётах."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List

import requests


class APIError(Exception):
    """Ошибка при обращении к внешнему сервису."""


class BaseAPI(ABC):
    """Интерфейс API сервисов с данными о самолётах."""

    @abstractmethod
    def _get_json(self, url: str, params: Dict[str, Any]) -> Any:
        """Выполнить GET-запрос и вернуть JSON."""

    @abstractmethod
    def get_country_coordinates(self, country: str) -> List[str]:
        """Вернуть boundingbox страны: юг, север, запад, восток."""

    @abstractmethod
    def get_aeroplanes(self, country: str) -> List[List[Any]]:
        """Вернуть самолёты в воздушном пространстве страны."""


class AeroplanesAPI(BaseAPI):
    """Работа с nominatim.openstreetmap.org и opensky-network.org."""

    def __init__(self) -> None:
        self.__openstreetmap_url = "https://nominatim.openstreetmap.org/search"
        self.__opensky_url = "https://opensky-network.org/api/states/all"
        self.__headers = {"User-Agent": "aeroplanes-coursework/1.0"}

    def _get_json(self, url: str, params: Dict[str, Any]) -> Any:
        try:
            response = requests.get(
                url, params=params, headers=self.__headers, timeout=15
            )
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as error:
            raise APIError(f"Не удалось получить данные: {error}") from error

    def get_country_coordinates(self, country: str) -> List[str]:
        if not country.strip():
            raise ValueError("Название страны не может быть пустым")
        data = self._get_json(
            self.__openstreetmap_url,
            {"country": country.strip(), "format": "json", "limit": 1},
        )
        try:
            box = data[0]["boundingbox"]
        except (IndexError, KeyError, TypeError) as error:
            raise APIError(f"Страна не найдена: {country}") from error
        if len(box) != 4:
            raise APIError("Сервис вернул некорректные координаты")
        return list(box)

    def get_aeroplanes(self, country: str) -> List[List[Any]]:
        south, north, west, east = self.get_country_coordinates(country)
        data = self._get_json(
            self.__opensky_url,
            {"lamin": south, "lamax": north, "lomin": west, "lomax": east},
        )
        if not isinstance(data, dict):
            raise APIError("Сервис вернул неожиданный ответ")
        return data.get("states") or []
