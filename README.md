# Telegram Bot - SOLID Architecture

Telegram бот с расширяемой архитектурой, следующей принципам SOLID.

## Архитектура

Проект использует слоистую архитектуру с разделением ответственности:

- **Core Layer** — базовые компоненты (конфигурация, логирование)
- **Service Layer** — бизнес-логика (проверка прав доступа)
- **Handler Layer** — обработчики команд (расширяемые через наследование)
- **Middleware Layer** — промежуточная обработка запросов
- **Entry Point** — точка входа и сборка зависимостей

### Принципы SOLID
- **SRP**: каждый модуль отвечает за одну задачу
- **OCP**: расширение через наследование без изменения кода
- **LSP**: все обработчики взаимозаменяемы
- **ISP**: минималистичные интерфейсы
- **DIP**: зависимость от абстракций через DI

## Структура проекта

telegram_bot/
├── .env.example
├── .env
├── requirements.txt
├── README.md
├── main.py
└── src/
    ├── core/
    │ ├── config.py
    │ └── logger.py
    └── bot/
    ├── services/
    │ └── access_service.py
    ├── handlers/
    │ ├── base_handler.py
    │ └── admin_handler.py
    └── middlewares/
        └── access_middleware.py


## Описание модулей

### Core Layer

#### `src/core/config.py`
**Назначение**: Загрузка и валидация конфигурации из `.env`

**Класс**: `Config`
- `__init__()` — загрузка переменных окружения
- `_get_required_env(key: str) -> str` — получение обязательной переменной
- `_parse_admin_ids() -> List[int]` — парсинг списка ID администраторов
- `_validate()` — валидация конфигурации
- `bot_token: str` — property для токена бота
- `admin_ids: List[int]` — property для списка ID администраторов
- `log_level: str` — property для уровня логирования

**Singleton**: `config`

#### `src/core/logger.py`
**Назначение**: Структурированное логирование

**Класс**: `Logger`
- `__init__(name: str)` — инициализация логгера
- `_configure()` — настройка форматирования и уровня
- `debug(message: str, **kwargs)` — debug логи
- `info(message: str, **kwargs)` — info логи
- `warning(message: str, **kwargs)` — warning логи
- `error(message: str, exc_info: Exception, **kwargs)` — error логи
- `critical(message: str, exc_info: Exception, **kwargs)` — critical логи

**Singleton**: `logger`

### Service Layer

#### `src/bot/services/access_service.py`
**Назначение**: Проверка прав доступа пользователей

**Класс**: `AccessService`
- `__init__(admin_ids: List[int])` — инициализация с списком администраторов
- `is_admin(user_id: int) -> bool` — проверка прав администратора
- `get_admin_count() -> int` — получение количества администраторов

**Singleton**: `access_service`

### Handler Layer

#### `src/bot/handlers/base_handler.py`
**Назначение**: Абстрактный базовый класс для всех обработчиков команд

**Класс**: `BaseHandler` (ABC)
- `command: str` — abstract property, название команды
- `handle(update: Update, context: ContextTypes) -> None` — abstract метод обработки
- `_send_message(update: Update, text: str) -> None` — вспомогательный метод отправки

#### `src/bot/handlers/admin_handler.py`
**Назначение**: Обработчик команды `/admin`

**Класс**: `AdminHandler` (наследует `BaseHandler`)
- `command: str` — возвращает "admin"
- `handle(update: Update, context: ContextTypes) -> None` — обработка команды с проверкой прав
- `_send_admin_panel(update: Update, message: str) -> None` — отправка панели администратора

**Singleton**: `admin_handler`

### Middleware Layer

#### `src/bot/middlewares/access_middleware.py`
**Назначение**: Автоматическая проверка прав перед выполнением команд

**Класс**: `AccessMiddleware` (наследует `BaseMiddleware`)
- `__init__(protected_commands: List[str])` — инициализация со списком защищённых команд
- `__call__(update: Update, context: ContextTypes, callback: Callable) -> Any` — обработка запроса

**Singleton**: `access_middleware`

### Entry Point

#### `src/main.py`
**Назначение**: Точка входа, сборка зависимостей и запуск бота

**Класс**: `TelegramBot`
- `__init__()` — инициализация
- `_register_handlers()` — регистрация обработчиков команд
- `_post_init(application: Application)` — действия после запуска
- `_post_shutdown(application: Application)` — действия перед остановкой
- `run()` — запуск бота

**Функция**: `main()` — главная функция запуска

## Расширение функционала

### Добавление новой команды

1. Создать новый класс в `src/bot/handlers/` наследуясь от `BaseHandler`
2. Реализовать `command` property и `handle()` метод
3. Создать singleton instance
4. Зарегистрировать в `src/main.py` в методе `_register_handlers()`

### Добавление новой настройки

1. Добавить переменную в `.env.example`
2. Добавить загрузку и валидацию в `src/core/config.py`
3. Добавить property для доступа

### Добавление нового сервиса

1. Создать класс в `src/bot/services/`
2. Использовать dependency injection через конструктор
3. Создать singleton instance
4. Внедрить в нужные обработчики

## Зависимости

- `python-telegram-bot==20.8` — Telegram Bot API
- `python-dotenv==1.0.1` — управление переменными окружения
