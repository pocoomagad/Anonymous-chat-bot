from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncSession
from sqlalchemy.pool import NullPool
from sqlalchemy.orm import DeclarativeBase

from src.config import database_settings

engine = create_async_engine(database_settings.POSTGRESQL_URL, poolclass=NullPool, echo=True)

Session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    def __repr__(self):
        return f"{self.__class__.__name__}"

