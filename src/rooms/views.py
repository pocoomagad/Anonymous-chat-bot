from aiogram import types, Router, F
from aiogram.filters import StateFilter
from aiogram.filters.command import Command
from aiogram.fsm.context import FSMContext

from fast_depends import inject

from src.users.enums import Status
from src.rooms.depends import RoomUseCaseDep
from src.moderation.exceptions import BanException

from src.main import bot

room_router = Router(name=__name__)

@inject
async def is_in_chat(message: types.Message, use_case: RoomUseCaseDep) -> bool:
    user = await use_case.user_service.get_user(message.from_user.id)
    if user is None:
        return False
    
    if message.text in ["/username", "/leave"]:
        return False

    return user.status == Status.IN_CHAT

@room_router.message(Command("search"), StateFilter(None))
@inject
async def searching_companion_handler(message: types.Message, use_case: RoomUseCaseDep):
    user_id = message.from_user.id

    await use_case.change_user_status(user_id, Status.IN_SEARCH)

    try:
        interlocutor_id = await use_case.search_interlocutor(user_id)
        if interlocutor_id:
            interlocutor_match = "💌 Собеседник найден\nМожете начинать общаться"

            await use_case.change_user_status(user_id, Status.IN_CHAT)
            await use_case.change_user_status(interlocutor_id, Status.IN_CHAT)

            await message.answer(interlocutor_match)
            await bot.send_message(chat_id=interlocutor_id, text=interlocutor_match)
        
        else:
            await message.answer("Вы находитесь в очереди, мы ищем собеседника...")
    except BanException:
        await message.answer("⛔ Вы не можете искать собеседника, так как вы находитесь в бане")

@room_router.message(is_in_chat, F.text)
@inject
async def texting_process(message: types.Message, use_case: RoomUseCaseDep):
    user_id = message.from_user.id

    interlocutor_id = await use_case.texting(user_id, message)
    await message.send_copy(interlocutor_id)        

@room_router.message(Command("username"))
@inject
async def send_username_process(message: types.Message, use_case: RoomUseCaseDep):
    user_id = message.from_user.id
    username = message.from_user.username

    user = await use_case.user_service.get_user(message.from_user.id)
    if user.status != Status.IN_CHAT:
        await message.answer("Вы не в комнате")

    interlocutor_id = await use_case.get_interlocutor_id(user_id)
    await bot.send_message(interlocutor_id, f"@{username}")

@room_router.message(Command("leave"))
@inject
async def leave_from_room_process(message: types.Message, use_case: RoomUseCaseDep):
    user_id = message.from_user.id

    user = await use_case.user_service.get_user(message.from_user.id)
    if user.status != Status.IN_CHAT:
        await message.answer("Вы не можете выйти не находясь в комнате")

    await use_case.leave_from_room(user_id)