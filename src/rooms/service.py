from abc import ABC, abstractmethod

from src.database.redis.core import rd

class AbstractRoomService(ABC):
    @abstractmethod
    async def create_room(self, room_data: dict) -> None:
        ...

    @abstractmethod
    async def get_room(self, user_id: int) -> int | None:
        ...

    @abstractmethod
    async def delete_room(self, key) -> None:
        ...

class RoomService(AbstractRoomService):
    @staticmethod
    async def create_room(room_data: dict) -> None:
        async with rd.pipeline() as pipe:
            await pipe.hset(name="active_chat", mapping=room_data)
            await pipe.execute()
        
    @staticmethod
    async def get_room(user_id: int) -> dict | None:
        async with rd.pipeline() as pipe:
            await pipe.hget("active_chat", user_id)
            interlocutor_id = await pipe.execute()

            if interlocutor_id is not None:
                return int("".join(map(str, interlocutor_id)))
            return 
        
    @staticmethod
    async def delete_room(key) -> None:
        async with rd.pipeline() as pipe:
            await pipe.hdel("active_chat", key)
            await pipe.execute()

class AbstractSearchingQueueSerive(ABC):
    @abstractmethod
    async def add_to_queue(self, user_id: int) -> None:
        ...
    
    @abstractmethod
    async def get_interlocutor(self) -> int:
        ...

class SearchingQueueService:
    @staticmethod
    async def add_to_queue(user_id: int):
        # Добавляем пользователя в список
        await rd.lpush("queue", user_id)

    @staticmethod
    async def get_interlocutor(user_id: int):
        """
        Пытается достать из очереди кого-то, кто не является текущим пользователем.
        """
        # Достаем последнего (самого старого в очереди)
        companion_id = await rd.rpop("queue")
        
        if not companion_id:
            return None
            
        # Защита от того, чтобы не соединить пользователя с самим собой
        if int(companion_id) == user_id:
            # Если вытащили себя, возвращаем обратно в начало очереди (слева)
            await rd.lpush("queue", user_id)
            return None

        return int(companion_id)
