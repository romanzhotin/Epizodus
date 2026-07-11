from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from app.utils.dialog_manager import clear_dialog
from app.utils.backup import save_all_backups

router = Router()


@router.message(Command("new"))
async def cmd_new(message: Message):
    user_id = message.from_user.id
    await clear_dialog(user_id)
    await save_all_backups()
    await message.answer("Расскажи о своём дне")
