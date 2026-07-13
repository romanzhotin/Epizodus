import asyncio
import logging
import tempfile
import os
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.enums import ChatAction
from app.utils.dialog_manager import add_message, get_dialog
from app.ai.agents import dialog_agent
from app.states import ViewState
from app.utils.speech import transcribe_voice

router = Router()


async def handle_text_internal(message: Message, state: FSMContext, text: str):
    user_id = message.from_user.id
    history = await get_dialog(user_id)
    try:
        reply = await asyncio.to_thread(dialog_agent.chat, text, history)
    except Exception as e:
        logging.error(f"Ошибка LLM: {e}")
        reply = "Извини, я временно не могу ответить. Попробуй позже"
    await add_message(user_id, "user", text)
    await add_message(user_id, "assistant", reply)
    await message.answer(reply)


@router.message(F.text, ~Command("start", "help", "new", "finish", "history", "view"), StateFilter(None))
async def handle_text(message: Message, state: FSMContext):
    user_id = message.from_user.id
    text = message.text

    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)

    history = await get_dialog(user_id)

    try:
        reply = await asyncio.to_thread(dialog_agent.chat, text, history)
    except Exception as e:
        logging.error(f"Ошибка при вызове LLM: {e}")
        reply = "Извини, я временно не могу ответить. Попробуй отправить своё сообщение позже"

    await add_message(user_id, "user", text)
    await add_message(user_id, "assistant", reply)

    await message.answer(reply)


@router.message(F.voice)
async def handle_voice(message: Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state == ViewState.waiting_for_entry_number:
        await message.answer("Пожалуйста, введи номер записи (число)")
        return

    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)

    file = await message.bot.get_file(message.voice.file_id)
    with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
        await message.bot.download_file(file.file_path, tmp.name)
        tmp_path = tmp.name

    text = await asyncio.to_thread(transcribe_voice, tmp_path)

    try:
        os.unlink(tmp_path)
    except Exception:
        pass

    if not text:
        await message.answer("Не удалось распознать голосовое сообщение. Попробуй ещё раз")
        return

    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
    await handle_text_internal(message, state, text)
