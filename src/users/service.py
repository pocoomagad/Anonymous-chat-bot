from abc import ABC, abstractmethod

from sqlalchemy import select, insert, update, func
from sqlalchemy.exc import IntegrityError

from src.database.postgresql.core import Session

from src.users.models import UserModel
from src.users.schemas import UserGet
from src.users.exceptions import UserAlreadyExistsException
from src.users.enums import Status

class AbstactUserService(ABC):
    @abstractmethod
    async def create_user(self, user_data: dict) -> int:
        ...

    @abstractmethod
    async def get_user(self) -> UserGet | None:
        ...

    @abstractmethod
    async def change_status(self, user_id: int, status: Status) -> None:
        ...

    @abstractmethod
    async def get_count_users(self) -> int:
        ...

class UserService(AbstactUserService):
    @staticmethod
    async def create_user(user_data: dict) -> int:
        async with Session() as session:
            stmt = (
                insert(UserModel)
                .values(**user_data)
                .returning(UserModel.tg_id)
            )
            try:
                user_id = await session.execute(stmt)
                await session.commit()
                return user_id.scalar()
            except IntegrityError:
                raise UserAlreadyExistsException
    
    @staticmethod
    async def get_user(user_id: int) -> UserGet | None:
        async with Session() as session:
            stmt = (
                select(UserModel)
                .filter(UserModel.tg_id == user_id)
            )
            result = await session.execute(stmt)
            await session.commit()

            obj = result.scalars().first()

            if obj:
                return UserGet.model_validate(obj, from_attributes=True)
            
            return None

    @staticmethod        
    async def change_status(user_id: int, status: Status) -> None:
        async with Session() as session:
            stmt = update(UserModel).filter(UserModel.tg_id == user_id).values(status=status)
            await session.execute(stmt)
            await session.commit()

    @staticmethod
    async def get_count_users() -> int:
        async with Session() as session:
            stmt = select(func.count()).select_from(UserModel)
            result = await session.execute(stmt)
            await session.commit()
            return result.scalar()