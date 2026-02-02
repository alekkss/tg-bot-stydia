"""Базовый абстрактный класс для обработчиков команд."""
from abc import ABC, abstractmethod
from telegram import Update
from telegram.ext import ContextTypes


class BaseHandler(ABC):
    """Абстрактный базовый класс для обработчиков команд.
    
    Следует принципам:
    - Single Responsibility: каждый наследник отвечает за свою команду
    - Open/Closed: новые команды добавляются через наследование
    - Liskov Substitution: все наследники взаимозаменяемы
    """
    
    @property
    @abstractmethod
    def command(self) -> str:
        """Название команды без слэша.
        
        Returns:
            Название команды (например, 'admin', 'start')
        """
        pass
    
    @abstractmethod
    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработать команду.
        
        Args:
            update: Объект обновления от Telegram
            context: Контекст выполнения команды
        """
        pass
    
    async def _send_message(self, update: Update, text: str) -> None:
        """Вспомогательный метод для отправки сообщения.
        
        Args:
            update: Объект обновления от Telegram
            text: Текст сообщения
        """
        if update.message:
            await update.message.reply_text(text)
