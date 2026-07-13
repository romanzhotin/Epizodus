import asyncio
import logging
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from app.utils.dialog_manager import add_message, get_dialog
from app.ai.agents import dialog_agent

router = Router()


@router.message(F.text, ~Command("start", "help", "new", "finish", "history", "view"), StateFilter(None))
async def handle_text(message: Message, state: FSMContext):
    user_id = message.from_user.id
    text = message.text

    history = await get_dialog(user_id)

    try:
        reply = await asyncio.to_thread(dialog_agent.chat, text, history)
    except Exception as e:
        logging.error(f"Ошибка при вызове LLM: {e}")
        reply = "Извини, я временно не могу ответить. Попробуй отправить своё сообщение позже"

    await add_message(user_id, "user", text)
    await add_message(user_id, "assistant", reply)

    await message.answer(reply)
