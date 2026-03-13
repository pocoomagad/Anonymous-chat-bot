import asyncio
from aiogram import Bot, Dispatcher

from src.config import bot_config

import logging

bot = Bot(bot_config.TOKEN)
dp = Dispatcher()

async def main() -> None:
    from src.rooms.views import room_router
    from src.users.views import user_router
    from src.middleware import AuthMiddleware

    logging.basicConfig(level=logging.INFO)

    dp.include_router(room_router)
    dp.include_router(user_router)

    dp.message.middleware(AuthMiddleware())

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())