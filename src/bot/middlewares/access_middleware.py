"""Middleware для проверки прав доступа."""
from typing import Callable, Any, Awaitable
from telegram import Update
from telegram.ext import BaseMiddleware, ContextTypes

from src.bot.services.access_service import access_service
from src.core.logger import logger


class AccessMiddleware(BaseMiddleware):
    """Middleware для проверки прав доступа к командам.
    
    Следует принципам:
    - Single Responsibility: отвечает только за проверку доступа
    - Dependency Inversion: использует AccessService через абстракцию
    """
    
    def __init__(self, protected_commands: list[str] | None = None) -> None:
        """Инициализация middleware.
        
        Args:
            protected_commands: Список команд, требующих проверки прав.
                               Если None, проверка не применяется автоматически.
        """
        super().__init__()
        self._protected_commands = set(protected_commands) if protected_commands else set()
        logger.info(f"AccessMiddleware инициализирован для команд: {self._protected_commands}")
    
    async def __call__(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        callback: Callable[[Update, ContextTypes.DEFAULT_TYPE], Awaitable[Any]]
    ) -> Any:
        """Обработка входящего обновления.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения
            callback: Следующий обработчик в цепочке
            
        Returns:
            Результат выполнения следующего обработчика
        """
        # Проверяем, является ли это командой
        if update.message and update.message.text and update.message.text.startswith("/"):
            command = update.message.text.split()[0][1:]  # Убираем "/" и берём команду
            
            # Если команда защищена, проверяем права
            if command in self._protected_commands:
                if not update.effective_user:
                    logger.warning(f"Команда /{command} без информации о пользователе")
                    return None
                
                user_id = update.effective_user.id
                
                if not access_service.is_admin(user_id):
                    logger.warning(f"Доступ к /{command} запрещён для пользователя {user_id}")
                    if update.message:
                        await update.message.reply_text(
                            "❌ Доступ запрещён. У вас нет прав для выполнения этой команды."
                        )
                    return None
        
        # Передаём управление следующему обработчику
        return await callback(update, context)


# Создание инстанса middleware с защищёнными командами
access_middleware = AccessMiddleware(protected_commands=["admin"])
