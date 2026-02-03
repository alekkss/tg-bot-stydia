"""Сервис отправки уведомлений пользователям."""
from typing import List, Optional
from telegram import Bot, Message, PhotoSize, Video, Document, Audio
from telegram.error import TelegramError, Forbidden, BadRequest

from src.core.logger import logger


class NotificationService:
    """Сервис для отправки уведомлений пользователям.
    
    Следует принципам:
    - Single Responsibility: отвечает только за отправку уведомлений
    - Dependency Inversion: зависит от Bot через конструктор
    """
    
    def __init__(self, bot: Bot) -> None:
        """Инициализация сервиса.
        
        Args:
            bot: Экземпляр Telegram бота
        """
        self._bot = bot
        logger.info("NotificationService инициализирован")
    
    def _is_user_unavailable_error(self, error: TelegramError) -> bool:
        """Проверить, является ли ошибка связанной с недоступностью пользователя.
        
        Args:
            error: Ошибка Telegram API
            
        Returns:
            True если пользователь недоступен (заблокировал бота, не запускал, удалён)
        """
        if isinstance(error, Forbidden):
            return True
        
        if isinstance(error, BadRequest):
            error_message = str(error).lower()
            unavailable_keywords = [
                "chat not found",
                "user is deactivated",
                "bot was blocked",
                "user_id_invalid"
            ]
            return any(keyword in error_message for keyword in unavailable_keywords)
        
        return False
    
    async def send_text_notification(
        self,
        user_ids: List[int],
        text: str,
        parse_mode: str = "HTML"
    ) -> int:
        """Отправить текстовое уведомление списку пользователей.
        
        Args:
            user_ids: Список Telegram ID получателей
            text: Текст сообщения
            parse_mode: Режим парсинга (HTML или Markdown)
            
        Returns:
            Количество успешно отправленных уведомлений
        """
        successful_count = 0
        
        for user_id in user_ids:
            try:
                await self._bot.send_message(
                    chat_id=user_id,
                    text=text,
                    parse_mode=parse_mode
                )
                successful_count += 1
                logger.debug(f"Уведомление отправлено пользователю {user_id}")
            except TelegramError as e:
                if self._is_user_unavailable_error(e):
                    logger.info(f"Пользователь {user_id} недоступен (не запускал бота или заблокировал): {e}")
                else:
                    logger.error(f"Ошибка отправки уведомления пользователю {user_id}", exc_info=e)
        
        logger.info(f"Отправлено {successful_count}/{len(user_ids)} уведомлений")
        return successful_count
    
    async def send_photo_notification(
        self,
        user_ids: List[int],
        photo: str | PhotoSize,
        caption: Optional[str] = None,
        parse_mode: str = "HTML"
    ) -> int:
        """Отправить фото-уведомление списку пользователей.
        
        Args:
            user_ids: Список Telegram ID получателей
            photo: File ID или объект фото
            caption: Подпись к фото
            parse_mode: Режим парсинга
            
        Returns:
            Количество успешно отправленных уведомлений
        """
        successful_count = 0
        
        for user_id in user_ids:
            try:
                await self._bot.send_photo(
                    chat_id=user_id,
                    photo=photo,
                    caption=caption,
                    parse_mode=parse_mode
                )
                successful_count += 1
                logger.debug(f"Фото-уведомление отправлено пользователю {user_id}")
            except TelegramError as e:
                if self._is_user_unavailable_error(e):
                    logger.info(f"Пользователь {user_id} недоступен (не запускал бота или заблокировал): {e}")
                else:
                    logger.error(f"Ошибка отправки фото пользователю {user_id}", exc_info=e)
        
        logger.info(f"Отправлено {successful_count}/{len(user_ids)} фото-уведомлений")
        return successful_count
    
    async def send_video_notification(
        self,
        user_ids: List[int],
        video: str | Video,
        caption: Optional[str] = None,
        parse_mode: str = "HTML"
    ) -> int:
        """Отправить видео-уведомление списку пользователей.
        
        Args:
            user_ids: Список Telegram ID получателей
            video: File ID или объект видео
            caption: Подпись к видео
            parse_mode: Режим парсинга
            
        Returns:
            Количество успешно отправленных уведомлений
        """
        successful_count = 0
        
        for user_id in user_ids:
            try:
                await self._bot.send_video(
                    chat_id=user_id,
                    video=video,
                    caption=caption,
                    parse_mode=parse_mode
                )
                successful_count += 1
                logger.debug(f"Видео-уведомление отправлено пользователю {user_id}")
            except TelegramError as e:
                if self._is_user_unavailable_error(e):
                    logger.info(f"Пользователь {user_id} недоступен (не запускал бота или заблокировал): {e}")
                else:
                    logger.error(f"Ошибка отправки видео пользователю {user_id}", exc_info=e)
        
        logger.info(f"Отправлено {successful_count}/{len(user_ids)} видео-уведомлений")
        return successful_count
    
    async def forward_message(
        self,
        user_ids: List[int],
        from_chat_id: int,
        message_id: int
    ) -> int:
        """Переслать сообщение списку пользователей.
        
        Args:
            user_ids: Список Telegram ID получателей
            from_chat_id: ID чата-источника
            message_id: ID сообщения для пересылки
            
        Returns:
            Количество успешно переслённых сообщений
        """
        successful_count = 0
        
        for user_id in user_ids:
            try:
                await self._bot.copy_message(
                    chat_id=user_id,
                    from_chat_id=from_chat_id,
                    message_id=message_id
                )
                successful_count += 1
                logger.debug(f"Сообщение переслано пользователю {user_id}")
            except TelegramError as e:
                if self._is_user_unavailable_error(e):
                    logger.info(f"Пользователь {user_id} недоступен (не запускал бота или заблокировал): {e}")
                else:
                    logger.error(f"Ошибка пересылки сообщения пользователю {user_id}", exc_info=e)
        
        logger.info(f"Переслано {successful_count}/{len(user_ids)} сообщений")
        return successful_count
