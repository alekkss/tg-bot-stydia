"""Точка входа приложения."""
from telegram.ext import (
    Application,
    CommandHandler,
    ConversationHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters
)

from src.core.config import config
from src.core.logger import logger
from src.bot.handlers.admin_handler import admin_handler
from src.bot.handlers.notification_handler import NotificationHandler
from src.bot.services.notification_service import NotificationService
from src.bot.states.notification_states import NotificationStates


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
        
        # Создание сервисов и обработчиков для уведомлений
        notification_service = NotificationService(bot=self._application.bot)
        notification_handler = NotificationHandler(notification_service=notification_service)
        
        # Регистрация ConversationHandler для процесса создания уведомлений
        notification_conversation = ConversationHandler(
            entry_points=[
                CallbackQueryHandler(
                    notification_handler.show_notification_menu,
                    pattern="^notifications$"
                )
            ],
            states={
                NotificationStates.NOTIFICATION_MENU.value: [
                    CallbackQueryHandler(
                        notification_handler.start_test_notification,
                        pattern="^notify_test$"
                    ),
                    CallbackQueryHandler(
                        notification_handler.show_broadcast_stub,
                        pattern="^notify_broadcast$"
                    ),
                    CallbackQueryHandler(
                        notification_handler.back_to_admin,
                        pattern="^back_to_admin$"
                    )
                ],
                NotificationStates.WAITING_TEST_MESSAGE.value: [
                    MessageHandler(
                        filters.TEXT | filters.PHOTO | filters.VIDEO,
                        notification_handler.receive_test_message
                    )
                ],
                NotificationStates.CONFIRM_TEST_MESSAGE.value: [
                    CallbackQueryHandler(
                        notification_handler.confirm_test_notification,
                        pattern="^confirm_yes$"
                    ),
                    CallbackQueryHandler(
                        notification_handler.cancel_test_notification,
                        pattern="^confirm_no$"
                    )
                ]
            },
            fallbacks=[
                CommandHandler("cancel", notification_handler.cancel)
            ],
            name="notification_conversation",
            persistent=False
        )
        
        self._application.add_handler(notification_conversation)
        logger.info("Зарегистрирован ConversationHandler для уведомлений")
    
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
                allowed_updates=["message", "callback_query"],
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
