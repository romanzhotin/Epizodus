from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from app.db.crud import get_or_create_user

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    if message.from_user is None:
        await message.answer("Не удалось определить пользователя")
        return

    user = message.from_user

    full_name = user.first_name
    if user.last_name:
        full_name += f" {user.last_name}"

    db_user = await get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        full_name=full_name
    )

    await message.answer(
        f"Привет, {full_name}!\n"
        f"Твой ID: {db_user.id}"
    )


@router.message(Command("help"))
async def cmd_help(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Доступные команды:\n/start\n/help")
