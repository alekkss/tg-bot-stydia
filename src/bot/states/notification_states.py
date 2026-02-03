"""Состояния для FSM обработки уведомлений."""
from enum import Enum, auto


class NotificationStates(Enum):
    """Состояния процесса создания и отправки уведомлений.
    
    Следует принципу Single Responsibility - только определение состояний.
    """
    
    # Главное меню уведомлений
    NOTIFICATION_MENU = auto()
    
    # Процесс создания тестового уведомления
    WAITING_TEST_MESSAGE = auto()  # Ожидание текста/медиа от пользователя
    CONFIRM_TEST_MESSAGE = auto()  # Подтверждение перед отправкой
    
    # Процесс отправки всей базе (будущий функционал)
    WAITING_BROADCAST_MESSAGE = auto()
    CONFIRM_BROADCAST_MESSAGE = auto()
