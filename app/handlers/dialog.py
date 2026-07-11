from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from app.utils.dialog_manager import add_message

router = Router()


@router.message(F.text, ~Command("start", "help", "new"))
async def handle_text(message: Message):
    user_id = message.from_user.id
    text = message.text

    await add_message(user_id, "user", text)

    # Заглушка
    reply = "Понял! Расскажи ещё что-нибудь"

    await add_message(user_id, "assistant", reply)

    await message.answer(reply)
