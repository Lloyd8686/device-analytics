# Device Stats API

Система учёта и анализа данных с устройств на FastAPI + Celery + PostgreSQL + Redis.

## Стек

| Компонент | Технология |
|-----------|------------|
| API | FastAPI |
| БД | PostgreSQL 16 |
| Очередь задач | Celery + Redis |
| Нагрузочное тестирование | Locust |
| Контейнеризация | Docker + docker-compose |

## Быстрый старт

```bash
# Клонировать / распаковать проект
cd device_stats

# Запустить все сервисы
docker compose up --build

# API доступен на
http://localhost:8000

# Swagger UI
http://localhost:8000/docs
```

## Структура проекта

```
device_stats/
├── app/
│   ├── api/v1/
│   │   ├── router.py       # Регистрация роутеров
│   │   ├── stats.py        # Эндпоинты статистики устройств
│   │   └── users.py        # Эндпоинты пользователей и устройств
│   ├── core/
│   │   └── config.py       # Настройки (pydantic-settings)
│   ├── db/
│   │   ├── base.py         # DeclarativeBase
│   │   └── session.py      # Engine + get_db dependency
│   ├── models/
│   │   └── models.py       # User, Device, DeviceStat
│   ├── schemas/
│   │   └── schemas.py      # Pydantic схемы запросов/ответов
│   ├── services/
│   │   ├── stats_service.py
│   │   └── user_service.py
│   ├── tasks/
│   │   ├── celery_app.py   # Инициализация Celery
│   │   └── analysis.py     # Асинхронные задачи анализа
│   ├── tests/
│   │   └── test_api.py     # pytest тесты
│   └── main.py
├── locust/
│   └── locustfile.py       # Сценарии нагрузочного тестирования
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env
```

## API — основные эндпоинты

### Пользователи
| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/v1/users/` | Создать пользователя |
| GET | `/api/v1/users/` | Список пользователей |
| GET | `/api/v1/users/{user_id}` | Получить пользователя |
| POST | `/api/v1/users/{user_id}/devices` | Добавить устройство пользователю |
| POST | `/api/v1/users/{user_id}/analyze` | Запустить анализ по всем устройствам пользователя |
| GET | `/api/v1/users/tasks/{task_id}` | Получить результат задачи анализа |

### Статистика устройств
| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/v1/stats/{device_id}` | Записать показания `{"x": float, "y": float, "z": float}` |
| GET | `/api/v1/stats/{device_id}` | Список всех показаний устройства |
| POST | `/api/v1/stats/{device_id}/analyze` | Запустить анализ (можно передать `?start=&end=`) |
| GET | `/api/v1/stats/tasks/{task_id}` | Получить результат задачи анализа |

### Результат анализа
```json
{
  "device_id": "dev-001",
  "x": { "min": -5.2, "max": 9.8, "count": 42, "sum": 123.4, "median": 2.1 },
  "y": { ... },
  "z": { ... }
}
```

## Нагрузочное тестирование (Locust)

```bash
# Запустить с профилем loadtest
docker compose --profile loadtest up

# Открыть веб-интерфейс Locust
http://localhost:8089
```

## Тесты

```bash
# Локально (нужен Python 3.12+)
pip install -r requirements.txt
pytest app/tests/ -v
```
