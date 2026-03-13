from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject

from fast_depends import inject

from src.users.depends import UserServiceDep

@inject
async def is_user_authorized(user_id: int, user_service: UserServiceDep) -> bool:
    return await user_service.get_user(user_id) is not None

class AuthMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        
        if not isinstance(event, Message):
            return await handler(event, data)

        user = data.get("event_from_user")
        
        if event.text not in ["/start"]:
            if not await is_user_authorized(user.id):
                await event.answer("⚠️ Доступ запрещен. Сначала авторизуйтесь: /start")
                return 

        return await handler(event, data)
