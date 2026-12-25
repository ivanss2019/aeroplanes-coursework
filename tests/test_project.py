import builtins
from pathlib import Path
from typing import Any, List
from unittest.mock import Mock, patch

import pytest
import requests

from src.aeroplane import Aeroplane
from src.api import AeroplanesAPI, APIError, BaseAPI
from src.storage import BaseStorage, JSONSaver, StorageError
from src.user_interaction import user_interaction
from src.utils import (
    filter_aeroplanes,
    get_aeroplanes_by_altitude,
    get_fastest_aeroplane,
    get_top_aeroplanes,
    print_aeroplanes,
    sort_aeroplanes,
)


def state(icao: str, call: str, country: str, alt: Any, speed: Any) -> List[Any]:
    row: List[Any] = [None] * 17
    row[0], row[1], row[2], row[7], row[8], row[9] = (
        icao,
        call,
        country,
        alt,
        False,
        speed,
    )
    return row


STATES = [
    state("a1", "UAL1 ", "United States", 10000.0, 200.0),
    state("a2", "IBE2", "Spain", 3000.0, 250.0),
    state("a3", "AFR3", "France", 12000.0, 100.0),
]


@pytest.fixture
def planes() -> List[Aeroplane]:
    return Aeroplane.cast_to_object_list(STATES)


def response(data: Any) -> Mock:
    return Mock(json=Mock(return_value=data))


@pytest.mark.parametrize("abstract", [BaseAPI, BaseStorage])
def test_abstract(abstract: type) -> None:
    with pytest.raises(TypeError):
        abstract()


@patch("src.api.requests.get")
def test_api_success(get: Mock) -> None:
    get.side_effect = [
        response([{"boundingbox": ["1", "2", "3", "4"]}]),
        response({"states": STATES}),
    ]
    assert AeroplanesAPI().get_aeroplanes("Spain") == STATES
    assert get.call_args.kwargs["params"] == {
        "lamin": "1",
        "lamax": "2",
        "lomin": "3",
        "lomax": "4",
    }


@pytest.mark.parametrize(
    "answers",
    [
        [response([])],
        [response([{"boundingbox": ["1"]}])],
        [response([{"boundingbox": ["1", "2", "3", "4"]}]), response([])],
        requests.ConnectionError("нет сети"),
    ],
)
def test_api_errors(answers: Any) -> None:
    with patch("src.api.requests.get", side_effect=answers):
        with pytest.raises(APIError):
            AeroplanesAPI().get_aeroplanes("Spain")


def test_api_empty_country() -> None:
    with pytest.raises(ValueError):
        AeroplanesAPI().get_aeroplanes("  ")


def test_cast_and_compare(planes: List[Aeroplane]) -> None:
    usa, spain, france = planes
    assert usa.callsign == "UAL1"
    assert france.is_higher_than(usa) and spain.is_faster_than(usa)
    assert france > usa >= spain and spain <= usa and usa != spain
    assert usa != "самолёт"
    assert "UAL1 | United States" in str(usa)
    assert Aeroplane.cast_to_object_list([[1]]) == []


def test_validation() -> None:
    empty = Aeroplane(None, " ", None, None)
    assert (empty.callsign, empty.origin_country) == ("Неизвестно", "Неизвестно")
    assert (empty.velocity, empty.altitude) == (0, 0)
    assert empty.key == ("Неизвестно", "Неизвестно")
    for args, error in (
        (("a", "b", -1, 0), ValueError),
        (("a", "b", 0, -5000), ValueError),
        (("a", "b", "быстро", 0), TypeError),
        ((5, "b", 0, 0), TypeError),
    ):
        with pytest.raises(error):
            Aeroplane(*args)


def test_utils(planes: List[Aeroplane], capsys: pytest.CaptureFixture[str]) -> None:
    assert filter_aeroplanes(planes, [" spain "]) == [planes[1]]
    assert filter_aeroplanes(planes, [""]) == planes
    assert get_aeroplanes_by_altitude(planes, "5000 - 11000") == [planes[0]]
    assert get_aeroplanes_by_altitude(planes, "") == planes
    ordered = sort_aeroplanes(planes)
    assert [a.altitude for a in ordered] == [12000, 10000, 3000]
    assert get_top_aeroplanes(ordered, 2) == ordered[:2]
    assert get_fastest_aeroplane(planes) is planes[1]
    print_aeroplanes([])
    assert "не найдены" in capsys.readouterr().out
    for bad in ("abc", "5 - 1"):
        with pytest.raises(ValueError):
            get_aeroplanes_by_altitude(planes, bad)
    with pytest.raises(ValueError):
        get_top_aeroplanes(planes, 0)
    with pytest.raises(ValueError):
        get_fastest_aeroplane([])


def test_json_saver(tmp_path: Path, planes: List[Aeroplane]) -> None:
    saver = JSONSaver(tmp_path / "a.json")
    assert saver.get_aeroplanes() == []
    saver.add_aeroplanes(planes)
    saver.add_aeroplane(planes[0])
    assert len(saver.get_aeroplanes()) == 3
    assert saver.get_aeroplanes(origin_country="spain")[0].icao24 == "a2"
    assert len(saver.get_aeroplanes(min_altitude=5000, max_altitude=11000)) == 1
    saver.delete_aeroplane(planes[0])
    assert len(saver.get_aeroplanes()) == 2
    with pytest.raises(ValueError):
        saver.get_aeroplanes(color="red")


def test_json_errors(tmp_path: Path, planes: List[Aeroplane]) -> None:
    path = tmp_path / "a.json"
    path.write_text("")
    assert JSONSaver(path).get_aeroplanes() == []
    path.write_text("{oops")
    with pytest.raises(StorageError):
        JSONSaver(path).add_aeroplane(planes[0])
    assert path.read_text() == "{oops"
    with pytest.raises(StorageError):
        JSONSaver(path / "inside.json").add_aeroplane(planes[0])


def run_dialog(answers: List[str], api: Mock, path: Path) -> None:
    with patch.object(builtins, "input", side_effect=answers):
        user_interaction(api, JSONSaver(path))


def test_dialog(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    api = Mock(get_aeroplanes=Mock(return_value=STATES))
    answers = ["Spain", "x", "0", "1", "", "bad", "", "IBE2"]
    run_dialog(answers, api, tmp_path / "a.json")
    out = capsys.readouterr().out
    assert "1. AFR3" in out and "2. " not in out
    assert "Самый быстрый: IBE2" in out and "Удалено записей: 1" in out


def test_dialog_problems(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "a.json"
    run_dialog(["x"], Mock(get_aeroplanes=Mock(side_effect=APIError("сбой"))), path)
    run_dialog(["x"], Mock(get_aeroplanes=Mock(return_value=[])), path)
    path.write_text("{oops")
    api = Mock(get_aeroplanes=Mock(return_value=STATES))
    run_dialog(["x", "1", "", ""], api, path)
    out = capsys.readouterr().out
    assert "сбой" in out and "сейчас нет" in out and "Не удалось прочитать" in out
