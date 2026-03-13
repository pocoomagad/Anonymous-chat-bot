from abc import ABC, abstractmethod

from aiogram.types import Message

from src.rooms.service import AbstractRoomService, AbstractSearchingQueueSerive
from src.users.service import AbstactUserService
from src.moderation.service import AbstractModerationService
from src.moderation.schemas import MessageProcessing, ValidateMessageException
from src.moderation.exceptions import BanException

from src.users.enums import Status

class AbstractRoomUseCase(ABC):
    @abstractmethod
    async def search_interlocutor(self, user_id: int, message: Message) -> None:
        ...

    @abstractmethod
    async def change_user_status(self, user_id: int, status: Status) -> None:
        ...

    @abstractmethod
    async def get_interlocutor_id(self, user_id: int) -> None:
        ...

    @abstractmethod
    async def texting(self, user_id: int, message: Message):
        ...

    @abstractmethod
    async def leave_from_room(self, user_id: int) -> None:
        ...

class RoomUseCase(AbstractRoomUseCase):
    def __init__(
            self, 
            user_service: AbstactUserService, 
            moderation_service: AbstractModerationService,
            room_service: AbstractRoomService,
            queue_service: AbstractSearchingQueueSerive
        ):
        self.user_service = user_service
        self.moderation_service = moderation_service
        self.room_service = room_service
        self.queue = queue_service

    async def search_interlocutor(self, user_id: int) -> None:
        await self.moderation_service.check_user_in_ban_list(user_id)
        
        await self.queue.add_to_queue(user_id)
        interlocutor_id = await self.queue.get_interlocutor(user_id)

        if interlocutor_id:
            room_data = {
                user_id: interlocutor_id,
                interlocutor_id: user_id
            }
            await self.room_service.create_room(room_data)
            return interlocutor_id
        
        return None
    
    async def change_user_status(self, user_id: int, status: Status) -> None:
        await self.user_service.change_status(user_id=user_id, status=status)

    async def get_interlocutor_id(self, user_id: int) -> int:
        return await self.room_service.get_room(user_id)
    
    async def texting(self, user_id: int, message: Message) -> ValidateMessageException | BanException | int | None:
        interlocutor_id = await self.get_interlocutor_id(user_id)
        try:
            MessageProcessing(message=message.text)
            return interlocutor_id
        except ValidateMessageException:
            await self.moderation_service.issue_a_warning_or_ban(user_id)
        except BanException:
            await message.answer("⛔ Вы забанены!")
        
    async def leave_from_room(self, user_id: int) -> None:
        interlocutor_id = await self.get_interlocutor_id(user_id)

        if not interlocutor_id:
            return

        for u_id in [interlocutor_id, user_id]:
            await self.user_service.change_status(user_id, status=Status.NOT_ACTIVE)
            await self.room_service.delete_room(u_id)