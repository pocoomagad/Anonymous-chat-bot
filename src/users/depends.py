from fast_depends import Depends

from typing import Annotated

from src.users.service import UserService

def get_user_service() -> UserService:
    return UserService()

UserServiceDep = Annotated[UserService, Depends(get_user_service)]