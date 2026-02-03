# Telegram Bot - SOLID Architecture

Telegram бот с расширяемой архитектурой, следующей принципам SOLID.

## Архитектура

Проект использует слоистую архитектуру с разделением ответственности:

- **Core Layer** — базовые компоненты (конфигурация, логирование)
- **Service Layer** — бизнес-логика (проверка прав доступа, отправка уведомлений)
- **Handler Layer** — обработчики команд и процессов (расширяемые через наследование)
- **States Layer** — определение состояний FSM для многошаговых процессов
- **Utils Layer** — вспомогательные утилиты (построение клавиатур)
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
└── main.py
    ├── src/
    ├── core/
    │ ├── config.py
    │ └── logger.py
    └── bot/
    ├── states/
    │ └── notification_states.py
    ├── utils/
    │ └── keyboard_builder.py
    ├── services/
    │ ├── access_service.py
    │ └── notification_service.py
    ├── handlers/
    │ ├── base_handler.py
    │ ├── admin_handler.py
    │ └── notification_handler.py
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

#### `src/bot/services/notification_service.py`
**Назначение**: Отправка уведомлений пользователям с поддержкой текста и медиа

**Класс**: `NotificationService`
- `__init__(bot: Bot)` — инициализация с экземпляром бота
- `send_text_notification(user_ids: List[int], text: str, parse_mode: str) -> int` — отправка текстового уведомления
- `send_photo_notification(user_ids: List[int], photo: str | PhotoSize, caption: str, parse_mode: str) -> int` — отправка фото
- `send_video_notification(user_ids: List[int], video: str | Video, caption: str, parse_mode: str) -> int` — отправка видео
- `forward_message(user_ids: List[int], from_chat_id: int, message_id: int) -> int` — пересылка сообщения

### States Layer

#### `src/bot/states/notification_states.py`
**Назначение**: Определение состояний FSM для процесса создания уведомлений

**Enum**: `NotificationStates`
- `NOTIFICATION_MENU` — главное меню выбора типа уведомления
- `WAITING_TEST_MESSAGE` — ожидание сообщения для тестовой рассылки
- `CONFIRM_TEST_MESSAGE` — подтверждение отправки тестового уведомления
- `WAITING_BROADCAST_MESSAGE` — ожидание сообщения для рассылки всей базе
- `CONFIRM_BROADCAST_MESSAGE` — подтверждение отправки рассылки всей базе

### Utils Layer

#### `src/bot/utils/keyboard_builder.py`
**Назначение**: Построение inline-клавиатур для UI бота

**Класс**: `KeyboardBuilder`
- `build_admin_menu() -> InlineKeyboardMarkup` — клавиатура главного меню администратора
- `build_notification_menu() -> InlineKeyboardMarkup` — клавиатура выбора типа уведомления
- `build_confirmation_keyboard() -> InlineKeyboardMarkup` — клавиатура подтверждения действия
- `build_custom_keyboard(buttons: List[List[Tuple[str, str]]]) -> InlineKeyboardMarkup` — построение кастомной клавиатуры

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
- `_send_admin_panel(update: Update, message: str) -> None` — отправка панели администратора с inline-кнопками

**Singleton**: `admin_handler`

#### `src/bot/handlers/notification_handler.py`
**Назначение**: Управление многошаговым процессом создания и отправки уведомлений через ConversationHandler

**Класс**: `NotificationHandler`
- `__init__(notification_service: NotificationService)` — инициализация с сервисом уведомлений
- `show_notification_menu(update: Update, context: ContextTypes) -> int` — показ меню выбора типа уведомления
- `start_test_notification(update: Update, context: ContextTypes) -> int` — начало создания тестового уведомления
- `receive_test_message(update: Update, context: ContextTypes) -> int` — получение сообщения и показ предпросмотра
- `confirm_test_notification(update: Update, context: ContextTypes) -> int` — подтверждение и отправка тестового уведомления
- `cancel_test_notification(update: Update, context: ContextTypes) -> int` — отмена и возврат к вводу
- `show_broadcast_stub(update: Update, context: ContextTypes) -> int` — заглушка для рассылки всей базе
- `back_to_admin(update: Update, context: ContextTypes) -> int` — возврат в админ-панель
- `cancel(update: Update, context: ContextTypes) -> int` — полная отмена процесса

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
- `_register_handlers()` — регистрация обработчиков команд и ConversationHandler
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

### Добавление нового многошагового процесса

1. Создать enum состояний в `src/bot/states/`
2. Создать handler класс в `src/bot/handlers/` с методами для каждого состояния
3. Зарегистрировать ConversationHandler в `src/main.py` с entry_points, states и fallbacks

### Добавление новой настройки

1. Добавить переменную в `.env.example`
2. Добавить загрузку и валидацию в `src/core/config.py`
3. Добавить property для доступа

### Добавление нового сервиса

1. Создать класс в `src/bot/services/`
2. Использовать dependency injection через конструктор
3. Создать singleton instance или инстанциировать в `_register_handlers()`
4. Внедрить в нужные обработчики

## Зависимости

- `python-telegram-bot==20.8` — Telegram Bot API
- `python-dotenv==1.0.1` — управление переменными окружения
