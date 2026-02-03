"""Обработчик процесса создания и отправки уведомлений."""
from typing import Optional
from telegram import Update, Message
from telegram.ext import ContextTypes, ConversationHandler

from src.bot.states.notification_states import NotificationStates
from src.bot.services.notification_service import NotificationService
from src.bot.utils.keyboard_builder import KeyboardBuilder
from src.core.config import config
from src.core.logger import logger


class NotificationHandler:
    """Обработчик процесса создания и отправки уведомлений.
    
    Следует принципам:
    - Single Responsibility: управляет только flow уведомлений
    - Dependency Inversion: использует NotificationService через интерфейс
    """
    
    def __init__(self, notification_service: NotificationService) -> None:
        """Инициализация обработчика.
        
        Args:
            notification_service: Сервис отправки уведомлений
        """
        self._notification_service = notification_service
        logger.info("NotificationHandler инициализирован")
    
    async def show_notification_menu(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> int:
        """Показать меню выбора типа уведомления.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения
            
        Returns:
            Следующее состояние FSM
        """
        query = update.callback_query
        if query:
            await query.answer()
            await query.edit_message_text(
                text="📢 <b>Отправка уведомлений</b>\n\nВыберите тип рассылки:",
                parse_mode="HTML",
                reply_markup=KeyboardBuilder.build_notification_menu()
            )
        
        logger.info(f"Меню уведомлений показано пользователю {update.effective_user.id}")
        return NotificationStates.NOTIFICATION_MENU.value
    
    async def start_test_notification(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> int:
        """Начать процесс создания тестового уведомления.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения
            
        Returns:
            Следующее состояние FSM
        """
        query = update.callback_query
        if query:
            await query.answer()
            await query.edit_message_text(
                text=(
                    "🧪 <b>Тестовое уведомление</b>\n\n"
                    "Пожалуйста, отправьте текст уведомления.\n\n"
                    "Вы можете использовать:\n"
                    "• Форматирование (<b>жирный</b>, <i>курсив</i>, <u>подчеркнутый</u>)\n"
                    "• Ссылки\n"
                    "• Смайлы 😊\n"
                    "• Медиафайлы (фото, видео)"
                ),
                parse_mode="HTML"
            )
        
        logger.info(f"Пользователь {update.effective_user.id} начал создание тестового уведомления")
        return NotificationStates.WAITING_TEST_MESSAGE.value
    
    async def receive_test_message(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> int:
        """Получить сообщение для тестового уведомления и показать предпросмотр.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения
            
        Returns:
            Следующее состояние FSM
        """
        if not update.message:
            return NotificationStates.WAITING_TEST_MESSAGE.value
        
        # Сохраняем сообщение в context для последующей отправки
        context.user_data['notification_message'] = update.message
        
        logger.info(f"Получено сообщение для теста от пользователя {update.effective_user.id}")
        
        # Отправляем предпросмотр
        await update.message.reply_text(
            text="👀 <b>Предпросмотр уведомления:</b>",
            parse_mode="HTML"
        )
        
        # Копируем сообщение для предпросмотра
        await update.message.copy(chat_id=update.effective_chat.id)
        
        # Запрашиваем подтверждение
        await update.message.reply_text(
            text=(
                "✅ Отправить это уведомление тестовой группе администраторов?\n\n"
                f"Получатели: {len(config.admin_ids)} чел."
            ),
            reply_markup=KeyboardBuilder.build_confirmation_keyboard()
        )
        
        return NotificationStates.CONFIRM_TEST_MESSAGE.value
    
    async def confirm_test_notification(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> int:
        """Обработать подтверждение отправки тестового уведомления.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения
            
        Returns:
            Конец разговора
        """
        query = update.callback_query
        if not query:
            return NotificationStates.CONFIRM_TEST_MESSAGE.value
        
        await query.answer()
        
        # Получаем сохраненное сообщение
        notification_message: Optional[Message] = context.user_data.get('notification_message')
        
        if not notification_message:
            await query.edit_message_text("❌ Ошибка: сообщение не найдено. Попробуйте снова.")
            logger.error("Сообщение не найдено в context.user_data")
            return ConversationHandler.END
        
        # Отправляем уведомление администраторам
        admin_ids = config.admin_ids
        
        try:
            successful_count = await self._notification_service.forward_message(
                user_ids=admin_ids,
                from_chat_id=notification_message.chat_id,
                message_id=notification_message.message_id
            )
            
            await query.edit_message_text(
                text=(
                    f"✅ <b>Тестовое уведомление успешно отправлено {successful_count} адресатам.</b>\n\n"
                    "Используйте /admin для возврата в админ-панель."
                ),
                parse_mode="HTML"
            )
            
            logger.info(
                f"Тестовое уведомление отправлено {successful_count}/{len(admin_ids)} получателям "
                f"пользователем {update.effective_user.id}"
            )
        
        except Exception as e:
            await query.edit_message_text(
                text="❌ Произошла ошибка при отправке уведомления. Попробуйте позже."
            )
            logger.error("Ошибка при отправке тестового уведомления", exc_info=e)
        
        # Очищаем данные пользователя
        context.user_data.clear()
        
        return ConversationHandler.END
    
    async def cancel_test_notification(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> int:
        """Отменить отправку и вернуться к вводу сообщения.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения
            
        Returns:
            Состояние ожидания сообщения
        """
        query = update.callback_query
        if query:
            await query.answer()
            await query.edit_message_text(
                text=(
                    "🧪 <b>Тестовое уведомление</b>\n\n"
                    "Пожалуйста, отправьте текст уведомления.\n\n"
                    "Вы можете использовать:\n"
                    "• Форматирование (<b>жирный</b>, <i>курсив</i>, <u>подчеркнутый</u>)\n"
                    "• Ссылки\n"
                    "• Смайлы 😊\n"
                    "• Медиафайлы (фото, видео)"
                ),
                parse_mode="HTML"
            )
        
        # Очищаем сохраненное сообщение
        context.user_data.pop('notification_message', None)
        
        logger.info(f"Пользователь {update.effective_user.id} отменил отправку и вернулся к вводу")
        return NotificationStates.WAITING_TEST_MESSAGE.value
    
    async def show_broadcast_stub(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> int:
        """Показать заглушку для рассылки всей базе.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения
            
        Returns:
            Конец разговора
        """
        query = update.callback_query
        if query:
            await query.answer()
            await query.edit_message_text(
                text=(
                    "📣 <b>Рассылка всей базе</b>\n\n"
                    "⚙️ Функционал находится в разработке.\n\n"
                    "Используйте /admin для возврата в админ-панель."
                ),
                parse_mode="HTML"
            )
        
        logger.info(f"Пользователь {update.effective_user.id} открыл заглушку рассылки всей базе")
        return ConversationHandler.END
    
    async def back_to_admin(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> int:
        """Вернуться в админ-панель.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения
            
        Returns:
            Конец разговора
        """
        query = update.callback_query
        if query:
            await query.answer()
            await query.edit_message_text(
                text=(
                    "🔧 <b>Админ-панель</b>\n\n"
                    "Выберите действие:"
                ),
                parse_mode="HTML",
                reply_markup=KeyboardBuilder.build_admin_menu()
            )
        
        logger.info(f"Пользователь {update.effective_user.id} вернулся в админ-панель")
        return ConversationHandler.END
    
    async def cancel(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> int:
        """Отменить процесс создания уведомления.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения
            
        Returns:
            Конец разговора
        """
        context.user_data.clear()
        
        if update.message:
            await update.message.reply_text(
                "❌ Операция отменена. Используйте /admin для возврата в панель."
            )
        
        logger.info(f"Пользователь {update.effective_user.id} отменил создание уведомления")
        return ConversationHandler.END
