"""Точка входа приложения."""
import asyncio
from telegram.ext import Application, CommandHandler

from src.core.config import config
from src.core.logger import logger
from src.bot.handlers.admin_handler import admin_handler


class TelegramBot:
    """Класс для управления Telegram ботом.
    
    Следует принципам:
    - Single Responsibility: отвечает только за инициализацию и запуск бота
    - Dependency Inversion: использует готовые компоненты через интерфейсы
    """
    
    def __init__(self) -> None:
        """Инициализация бота."""
        self._application: Application | None = None
        logger.info("TelegramBot инициализирован")
    
    def _register_handlers(self) -> None:
        """Регистрация обработчиков команд.
        
        Здесь регистрируются все команды бота.
        Для добавления новой команды достаточно создать новый handler
        и добавить его регистрацию в этот метод.
        """
        if not self._application:
            raise RuntimeError("Application не инициализирован")
        
        # Регистрация команды /admin
        self._application.add_handler(
            CommandHandler(admin_handler.command, admin_handler.handle)
        )
        logger.info(f"Зарегистрирована команда /{admin_handler.command}")
        
        # Здесь можно добавить регистрацию других команд
        # Пример:
        # self._application.add_handler(
        #     CommandHandler(start_handler.command, start_handler.handle)
        # )
    
    async def _post_init(self, application: Application) -> None:
        """Действия после инициализации приложения.
        
        Args:
            application: Инициализированное приложение
        """
        logger.info("Бот успешно запущен и готов к работе")
    
    async def _post_shutdown(self, application: Application) -> None:
        """Действия после остановки приложения.
        
        Args:
            application: Приложение перед остановкой
        """
        logger.info("Бот остановлен")
    
    def run(self) -> None:
        """Запуск бота."""
        try:
            logger.info("Запуск Telegram бота...")
            
            # Создание приложения
            self._application = (
                Application.builder()
                .token(config.bot_token)
                .post_init(self._post_init)
                .post_shutdown(self._post_shutdown)
                .build()
            )
            
            # Регистрация обработчиков
            self._register_handlers()
            
            # Запуск polling
            logger.info("Начинаю polling...")
            self._application.run_polling(
                allowed_updates=["message"],
                drop_pending_updates=True
            )
            
        except Exception as e:
            logger.critical("Критическая ошибка при запуске бота", exc_info=e)
            raise


def main() -> None:
    """Главная функция запуска приложения."""
    try:
        bot = TelegramBot()
        bot.run()
    except KeyboardInterrupt:
        logger.info("Получен сигнал остановки (Ctrl+C)")
    except Exception as e:
        logger.critical("Необработанная ошибка в главной функции", exc_info=e)
        raise


if __name__ == "__main__":
    main()
