"""Сервис проверки прав доступа пользователей."""
from typing import List

from src.core.config import config
from src.core.logger import logger


class AccessService:
    """Сервис для проверки прав доступа пользователей.
    
    Следует принципу Single Responsibility - отвечает только за проверку прав доступа.
    """
    
    def __init__(self, admin_ids: List[int]) -> None:
        """Инициализация сервиса с списком ID администраторов.
        
        Args:
            admin_ids: Список Telegram ID администраторов
        """
        self._admin_ids = set(admin_ids)  # Используем set для O(1) поиска
        logger.info(f"AccessService инициализирован с {len(self._admin_ids)} администраторами")
    
    def is_admin(self, user_id: int) -> bool:
        """Проверить, является ли пользователь администратором.
        
        Args:
            user_id: Telegram ID пользователя
            
        Returns:
            True если пользователь администратор, иначе False
        """
        is_admin = user_id in self._admin_ids
        
        if is_admin:
            logger.debug(f"Пользователь {user_id} имеет права администратора")
        else:
            logger.warning(f"Пользователь {user_id} попытался получить доступ без прав администратора")
        
        return is_admin
    
    def get_admin_count(self) -> int:
        """Получить количество администраторов.
        
        Returns:
            Количество администраторов
        """
        return len(self._admin_ids)


# Singleton instance с инициализацией из конфигурации
access_service = AccessService(admin_ids=config.admin_ids)
