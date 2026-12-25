"""Класс самолёта."""

from typing import Any, Dict, List, Optional, Tuple


class Aeroplane:
    """Самолёт: позывной, страна регистрации, скорость (м/с), высота (м)."""

    __slots__ = (
        "__callsign",
        "__origin_country",
        "__velocity",
        "__altitude",
        "__on_ground",
        "__icao24",
    )

    def __init__(
        self,
        callsign: Optional[str],
        origin_country: Optional[str],
        velocity: Optional[float],
        altitude: Optional[float],
        on_ground: bool = False,
        icao24: str = "",
    ) -> None:
        self.__callsign: str = self.__validate_text(callsign)
        self.__origin_country: str = self.__validate_text(origin_country)
        self.__velocity: float = self.__validate_number(velocity, 0, "Скорость")
        # Барометрическая высота у аэродромов ниже уровня моря отрицательна.
        self.__altitude: float = self.__validate_number(altitude, -1000, "Высота")
        self.__on_ground: bool = bool(on_ground)
        self.__icao24: str = icao24 or ""

    @staticmethod
    def __validate_text(value: Optional[str]) -> str:
        if value is None:
            return "Неизвестно"
        if not isinstance(value, str):
            raise TypeError("Ожидалась строка")
        return value.strip() or "Неизвестно"

    @staticmethod
    def __validate_number(value: Optional[float], minimum: float, name: str) -> float:
        if value is None:
            return 0.0
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name}: ожидалось число")
        if not minimum <= value < float("inf"):
            raise ValueError(f"{name}: недопустимое значение {value}")
        return float(value)

    @property
    def callsign(self) -> str:
        return self.__callsign

    @property
    def origin_country(self) -> str:
        return self.__origin_country

    @property
    def velocity(self) -> float:
        return self.__velocity

    @property
    def altitude(self) -> float:
        return self.__altitude

    @property
    def on_ground(self) -> bool:
        return self.__on_ground

    @property
    def icao24(self) -> str:
        return self.__icao24

    @property
    def key(self) -> Tuple[str, ...]:
        """Признак, по которому самолёты различаются в хранилище."""
        if self.icao24:
            return (self.icao24,)
        return (self.callsign, self.origin_country)

    def is_faster_than(self, other: "Aeroplane") -> bool:
        return self.velocity > other.velocity

    def is_higher_than(self, other: "Aeroplane") -> bool:
        return self.altitude > other.altitude

    def __eq__(self, other: object) -> bool:
        """Операторы сравнения: сначала высота, при равенстве — скорость."""
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return (self.altitude, self.velocity) == (other.altitude, other.velocity)

    def __lt__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return (self.altitude, self.velocity) < (other.altitude, other.velocity)

    def __le__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self < other or self == other

    def __str__(self) -> str:
        status = "на земле" if self.on_ground else "в воздухе"
        return (
            f"{self.callsign} | {self.origin_country} | "
            f"высота {self.altitude:.0f} м | скорость {self.velocity:.0f} м/с | "
            f"{status}"
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "icao24": self.icao24,
            "callsign": self.callsign,
            "origin_country": self.origin_country,
            "velocity": self.velocity,
            "altitude": self.altitude,
            "on_ground": self.on_ground,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Aeroplane":
        return cls(**data)

    @classmethod
    def cast_to_object_list(cls, states: List[List[Any]]) -> List["Aeroplane"]:
        """Преобразовать ответ OpenSky в объекты, пропуская битые записи."""
        result = []
        for state in states:
            try:
                altitude = state[7] if state[7] is not None else state[13]
                result.append(
                    cls(state[1], state[2], state[9], altitude, state[8], state[0])
                )
            except (IndexError, TypeError, ValueError):
                continue
        return result
