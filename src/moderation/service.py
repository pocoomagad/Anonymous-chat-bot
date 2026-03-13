from abc import ABC, abstractmethod

from typing import Any
from datetime import datetime, timezone, timedelta

from sqlalchemy import select, insert, exists
from sqlalchemy.exc import IntegrityError

from src.database.postgresql.core import Session

from src.moderation.models import BanModel, WarningModel
from src.moderation.schemas import BanSchema
from src.moderation.exceptions import BanException

class AbstractModerationService(ABC):
    @abstractmethod
    async def issue_a_warning_or_ban(self, user_id: int) -> int | BanException:
        ...

    @abstractmethod
    async def check_user_in_ban_list(self, user_id: int) -> bool:
        ...

    @abstractmethod
    async def _ban_user(self, ban_info: dict[str, Any]) -> None:
        ...

class ModerationService(AbstractModerationService):
    async def issue_a_warning_or_ban(self, user_id: int) -> int | BanException:
        try:
            async with Session() as session:
                stmt = insert(WarningModel).values(id=user_id, count=WarningModel.count + 1).returning(WarningModel.count)
                result = await session.execute(stmt)
                await session.commit()
                return result.scalar()
            
        except IntegrityError:
            ban_info = BanSchema(id=user_id, exp=datetime.time(timezone.utc()) + timedelta(days=30))
            return await self._ban_user(ban_info.model_dump())

    @staticmethod
    async def check_user_in_ban_list(user_id: int) -> BanException | None:
        async with Session() as session:
            stmt = select(exists(BanModel)).filter_by(id=user_id)
            result = await session.execute(stmt)
            await session.commit()
            if result.scalar():
                raise BanException
    
    @staticmethod
    async def _ban_user(ban_info: dict[str, Any]) -> BanException:
        async with Session() as session:
            stmt = insert(BanModel).values(**ban_info)
            await session.execute(stmt)
            await session.commit()
            raise BanException