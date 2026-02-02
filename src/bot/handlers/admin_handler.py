"""Обработчик команды /admin."""
from telegram import Update
from telegram.ext import ContextTypes

from .base_handler import BaseHandler
from src.bot.services.access_service import access_service
from src.core.logger import logger


class AdminHandler(BaseHandler):
    """Обработчик команды /admin.
    
    Следует принципам:
    - Single Responsibility: отвечает только за команду /admin
    - Dependency Inversion: зависит от AccessService через интерфейс
    """
    
    @property
    def command(self) -> str:
        """Название команды."""
        return "admin"
    
    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработать команду /admin.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения команды
        """
        if not update.effective_user:
            logger.warning("Получена команда /admin без информации о пользователе")
            return
        
        user_id = update.effective_user.id
        username = update.effective_user.username or "без username"
        
        logger.info(f"Команда /admin от пользователя {user_id} (@{username})")
        
        # Проверка прав доступа через сервис
        if not access_service.is_admin(user_id):
            await self._send_message(
                update,
                "❌ Доступ запрещён. У вас нет прав администратора."
            )
            return
        
        # Заглушка для администраторов
        admin_message = (
            "🔧 <b>Админ-панель</b>\n\n"
            "⚙️ Панель находится в разработке.\n"
            "🚀 Скоро здесь появятся инструменты управления ботом."
        )
        
        await self._send_admin_panel(update, admin_message)
    
    async def _send_admin_panel(self, update: Update, message: str) -> None:
        """Отправить сообщение админ-панели.
        
        Args:
            update: Объект обновления от Telegram
            message: Текст сообщения
        """
        if update.message:
            await update.message.reply_text(
                message,
                parse_mode="HTML"
            )
            logger.info(f"Админ-панель показана пользователю {update.effective_user.id}")


# Singleton instance
admin_handler = AdminHandler()
