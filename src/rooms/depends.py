from fast_depends import Depends

from typing import Annotated

from src.users.depends import UserServiceDep
from src.moderation.depends import ModerationServiceDep

from src.rooms.service import RoomService, SearchingQueueService
from src.rooms.usecase import RoomUseCase

def get_room_service() -> RoomService:
    return RoomService()

def get_searching_queue_service() -> SearchingQueueService:
    return SearchingQueueService()

RoomServiceDep = Annotated[RoomService, Depends(get_room_service)]

SearchingQueueServiceDep = Annotated[SearchingQueueService, Depends(get_searching_queue_service)]

def get_room_use_case(
        user_service: UserServiceDep,
        moderation_service: ModerationServiceDep,
        room_service: RoomServiceDep, 
        searching_queue_service: SearchingQueueServiceDep
    ) -> RoomUseCase:
        return RoomUseCase(user_service, moderation_service, room_service, searching_queue_service)

RoomUseCaseDep = Annotated[RoomUseCase, Depends(get_room_use_case)]