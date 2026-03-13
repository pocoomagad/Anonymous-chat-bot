from pydantic_settings import BaseSettings

from dotenv import load_dotenv

load_dotenv()

class DatabaseSettings(BaseSettings):
    POSTGRESQL_URL: str
    REDIS_URL: str

database_settings = DatabaseSettings()

class BotConfig(BaseSettings):
    TOKEN: str

bot_config = BotConfig()