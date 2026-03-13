from aiogram import types, Router, F
from aiogram.filters.command import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from fast_depends import inject

from src.users.depends import UserServiceDep
from src.users.schemas import UserCreate
from src.users.enums import AuthorizationEnum, Status

user_router = Router(name=__name__)

class UserState(StatesGroup):
    name = State()
    gender = State()
    age = State()

def anket_kb() -> types.InlineKeyboardMarkup:
    btns = [
        [
            types.InlineKeyboardButton(text="Пол", callback_data="gender"),
            types.InlineKeyboardButton(text="Возвраст", callback_data="age")
        ]
    ]
    keyboard = types.InlineKeyboardMarkup(keyboard=btns)
    return keyboard

def gender_kb() -> types.ReplyKeyboardMarkup:
    btns = [
        [
            types.KeyboardButton(text="👱 Я М"),
            types.KeyboardButton(text="👩 Я Д")
        ]
    ]
    keyboard = types.ReplyKeyboardMarkup(keyboard=btns, resize_keyboard=True, input_field_placeholder="Выберите пол...")
    return keyboard

@user_router.message(CommandStart())
@inject
async def start_handler(message: types.Message, state: FSMContext, user_service: UserServiceDep) -> None:
    initial_message = "пока пусто"

    user_exists = await user_service.get_user(message.from_user.id)
    
    if user_exists:
        await message.answer(initial_message)

    else:
        await state.update_data(name=message.from_user.full_name)
        await state.set_state(UserState.gender)
        await message.answer("💥 Пожалуйста выберите кто вы...", reply_markup=gender_kb())

@user_router.message(F.text.in_(["👱 Я М", "👩 Я Д"]), UserState.gender)
async def get_gender_process(message: types.Message, state: FSMContext) -> None:
    await state.update_data(gender=message.text.replace(" Я ", " "))
    await state.set_state(UserState.age)
    await message.answer("🧠 Укажите ваш возраст", reply_markup=types.ReplyKeyboardRemove())

@user_router.message(F.text, UserState.age)
@inject
async def get_age_process(message: types.Message, state: FSMContext, user_service: UserServiceDep) -> None:
    await state.update_data(age=message.text)

    state_data = await state.get_data()
    user_dict = UserCreate(
        tg_id=message.from_user.id,
        name=message.from_user.full_name,
        gender=state_data["gender"],
        age=state_data["age"],
        status=Status.NOT_ACTIVE
        ).model_dump()
    
    await state.update_data(authorize=AuthorizationEnum.AUTHORIZED)

    await user_service.create_user(user_dict)
    await message.answer("✅ Анкета создана, можете начинать искать собеседника командой /search")
    await state.clear()

@user_router.message(Command("anket"))
@inject
async def get_anket_process(message: types.Message, user_service: UserServiceDep) -> None:
    user_id = message.from_user.id

    user = await user_service.get_user(user_id)
    
    await message.answer(f"💬 Имя: {user.name}\n🧠 Возраст: {user.age}\n{user.gender.value}")