# Самолёты в воздушном пространстве стран

Программа получает координаты страны (nominatim.openstreetmap.org) и самолёты
в этих границах (opensky-network.org), показывает топ по высоте и сохраняет
данные в JSON.

## Установка и запуск

```bash
poetry install
poetry run python main.py
```

## Возможности

- поиск самолётов по стране (название на английском);
- топ N по высоте полёта (по убыванию);
- фильтр по странам регистрации и диапазону высот;
- самый быстрый самолёт из выборки;
- сохранение в `data/aeroplanes.json` и удаление по позывному.

Границы страны — прямоугольник, поэтому в выборку попадают и соседние районы.

## Структура

- `src/api.py` — `BaseAPI`, `AeroplanesAPI`;
- `src/aeroplane.py` — `Aeroplane`;
- `src/storage.py` — `BaseStorage`, `JSONSaver`;
- `src/utils.py`, `src/user_interaction.py` — обработка и диалог.

## Проверки

```bash
poetry run pytest --cov --cov-report=term-missing --cov-report=html
poetry run flake8 .
poetry run black --check .
poetry run isort --check-only .
poetry run mypy
```
