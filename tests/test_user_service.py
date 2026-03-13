import pytest
from src.users.service import UserService

@pytest.fixture
def fake_user_data() -> dict:
    FAKE_USER_DATA = {
        "tg_id": 1903434,
        "name": "Ivan",
        "age": 40,
        "gender": "MALE"
    }
    
    return FAKE_USER_DATA

@pytest.mark.asyncio
class TestUserService:

    async def test_get_user_success(self, fake_user_data):
        user_id = await UserService.create_user(fake_user_data)

        user = await UserService.get_user(user_id)

        assert user is not None
        assert user.name == fake_user_data["name"]
        assert user.age == fake_user_data["age"]

    async def test_get_user_not_found(self):
        # Act
        user = await UserService.get_user(999) # Несуществующий ID

        # Assert
        assert user is None
