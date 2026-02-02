"""Модуль логирования приложения."""
import logging
import sys
from typing import Optional

from .config import config


class Logger:
    """Класс для настройки и управления логированием.
    
    Следует принципу Single Responsibility - отвечает только за логирование.
    """
    
    def __init__(self, name: str = "telegram_bot") -> None:
        """Инициализация логгера.
        
        Args:
            name: Имя логгера
        """
        self._logger = logging.getLogger(name)
        self._configure()
    
    def _configure(self) -> None:
        """Настройка логгера с форматированием и уровнем из конфигурации."""
        # Устанавливаем уровень логирования из конфигурации
        log_level = getattr(logging, config.log_level, logging.INFO)
        self._logger.setLevel(log_level)
        
        # Проверяем, есть ли уже обработчики (избегаем дублирования)
        if not self._logger.handlers:
            # Создаем обработчик для вывода в консоль
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(log_level)
            
            # Формат логов: время - уровень - сообщение
            formatter = logging.Formatter(
                fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            )
            console_handler.setFormatter(formatter)
            
            self._logger.addHandler(console_handler)
    
    def debug(self, message: str, **kwargs) -> None:
        """Логирование debug-сообщения."""
        self._logger.debug(message, extra=kwargs)
    
    def info(self, message: str, **kwargs) -> None:
        """Логирование info-сообщения."""
        self._logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs) -> None:
        """Логирование warning-сообщения."""
        self._logger.warning(message, extra=kwargs)
    
    def error(self, message: str, exc_info: Optional[Exception] = None, **kwargs) -> None:
        """Логирование error-сообщения.
        
        Args:
            message: Сообщение об ошибке
            exc_info: Информация об исключении
            **kwargs: Дополнительные параметры
        """
        self._logger.error(message, exc_info=exc_info, extra=kwargs)
    
    def critical(self, message: str, exc_info: Optional[Exception] = None, **kwargs) -> None:
        """Логирование critical-сообщения.
        
        Args:
            message: Критическое сообщение
            exc_info: Информация об исключении
            **kwargs: Дополнительные параметры
        """
        self._logger.critical(message, exc_info=exc_info, extra=kwargs)


# Singleton instance
logger = Logger()
