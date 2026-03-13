from pydantic import BaseModel, Field

from src.users.enums import Gender, Status

class UserGet(BaseModel):
    name: str = Field(max_length=50, min_length=1)
    age: int = Field(ge=14, le=100)
    gender: Gender
    status: Status

class UserCreate(UserGet):
    tg_id: int