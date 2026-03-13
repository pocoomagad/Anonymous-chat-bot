from redis import asyncio as aioredis

from src.config import database_settings

rd = aioredis.from_url(database_settings.REDIS_URL, encoding="utf-8", decode_responses=True)