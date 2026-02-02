"""Модуль конфигурации приложения."""
import os
from typing import List
from dotenv import load_dotenv


class Config:
    """Класс конфигурации приложения.
    
    Загружает настройки из .env файла и валидирует их.
    Следует принципу Single Responsibility - отвечает только за конфигурацию.
    """
    
    def __init__(self) -> None:
        """Инициализация конфигурации с загрузкой из .env файла."""
        load_dotenv()
        
        self._bot_token: str = self._get_required_env("BOT_TOKEN")
        self._admin_ids: List[int] = self._parse_admin_ids()
        self._log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()
        
        self._validate()
    
    def _get_required_env(self, key: str) -> str:
        """Получить обязательную переменную окружения.
        
        Args:
            key: Название переменной окружения
            
        Returns:
            Значение переменной
            
        Raises:
            ValueError: Если переменная не найдена
        """
        value = os.getenv(key)
        if not value:
            raise ValueError(f"Переменная окружения {key} не найдена в .env файле")
        return value
    
    def _parse_admin_ids(self) -> List[int]:
        """Парсинг списка ID администраторов из строки.
        
        Returns:
            Список ID администраторов
            
        Raises:
            ValueError: Если формат ID некорректен
        """
        admin_ids_str = self._get_required_env("ADMIN_IDS")
        try:
            return [int(id_str.strip()) for id_str in admin_ids_str.split(",") if id_str.strip()]
        except ValueError as e:
            raise ValueError(f"Некорректный формат ADMIN_IDS: {e}")
    
    def _validate(self) -> None:
        """Валидация конфигурации.
        
        Raises:
            ValueError: Если конфигурация невалидна
        """
        if not self._admin_ids:
            raise ValueError("Список ADMIN_IDS не может быть пустым")
        
        valid_log_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if self._log_level not in valid_log_levels:
            raise ValueError(f"LOG_LEVEL должен быть одним из: {valid_log_levels}")
    
    @property
    def bot_token(self) -> str:
        """Получить токен Telegram бота."""
        return self._bot_token
    
    @property
    def admin_ids(self) -> List[int]:
        """Получить список ID администраторов."""
        return self._admin_ids.copy()  # Возвращаем копию для иммутабельности
    
    @property
    def log_level(self) -> str:
        """Получить уровень логирования."""
        return self._log_level


# Singleton instance
config = Config()
