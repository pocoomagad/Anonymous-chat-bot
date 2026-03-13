from fast_depends import Depends
from typing import Annotated

from src.moderation.service import ModerationService

def get_moderation_service() -> ModerationService:
    return ModerationService()

ModerationServiceDep = Annotated[ModerationService, Depends(get_moderation_service)]