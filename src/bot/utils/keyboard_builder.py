"""Утилита для построения inline-клавиатур."""
from typing import List, Tuple
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


class KeyboardBuilder:
    """Построитель inline-клавиатур для Telegram бота.
    
    Следует принципу Single Responsibility - отвечает только за создание клавиатур.
    """
    
    @staticmethod
    def build_admin_menu() -> InlineKeyboardMarkup:
        """Построить главное меню администратора.
        
        Returns:
            Inline-клавиатура с кнопками админ-панели
        """
        keyboard = [
            [InlineKeyboardButton("📢 Отправка уведомлений", callback_data="notifications")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def build_notification_menu() -> InlineKeyboardMarkup:
        """Построить меню выбора типа уведомления.
        
        Returns:
            Inline-клавиатура с типами рассылки
        """
        keyboard = [
            [InlineKeyboardButton("🧪 Тест", callback_data="notify_test")],
            [InlineKeyboardButton("📣 Вся база", callback_data="notify_broadcast")],
            [InlineKeyboardButton("◀️ Назад", callback_data="back_to_admin")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def build_confirmation_keyboard() -> InlineKeyboardMarkup:
        """Построить клавиатуру подтверждения действия.
        
        Returns:
            Inline-клавиатура с кнопками "Да" и "Нет"
        """
        keyboard = [
            [
                InlineKeyboardButton("✅ Да", callback_data="confirm_yes"),
                InlineKeyboardButton("❌ Нет", callback_data="confirm_no")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def build_custom_keyboard(buttons: List[List[Tuple[str, str]]]) -> InlineKeyboardMarkup:
        """Построить кастомную клавиатуру из списка кнопок.
        
        Args:
            buttons: Список строк кнопок, где каждая кнопка это (текст, callback_data)
            
        Returns:
            Inline-клавиатура
            
        Example:
            buttons = [
                [("Кнопка 1", "callback1"), ("Кнопка 2", "callback2")],
                [("Кнопка 3", "callback3")]
            ]
        """
        keyboard = [
            [InlineKeyboardButton(text, callback_data=callback) for text, callback in row]
            for row in buttons
        ]
        return InlineKeyboardMarkup(keyboard)
