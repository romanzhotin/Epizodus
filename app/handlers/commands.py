import asyncio
import logging
from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, BufferedInputFile
from aiogram.filters import Command
from app.utils.dialog_manager import clear_dialog, get_dialog
from app.utils.backup import save_all_backups
from app.ai.agents import summary_agent, image_prompt_agent
from app.ai.image import get_image_generator

image_generator = get_image_generator()

router = Router()


@router.message(Command("new"))
async def cmd_new(message: Message):
    user_id = message.from_user.id
    await clear_dialog(user_id)
    await save_all_backups()
    await message.answer("Расскажи о своём дне")


def get_summary_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Сохранить", callback_data="save_summary"),
                InlineKeyboardButton(text="Изменить", callback_data="edit_summary")
            ]
        ]
    )


@router.message(Command("finish"))
async def cmd_finish(message: Message):
    user_id = message.from_user.id
    dialog = await get_dialog(user_id)

    if not dialog:
        await message.answer("У тебя пока нет записей для подведения итогов. Напиши что-нибудь о своём дне")
        return

    wait_msg = await message.answer("Анализирую твой день...")

    try:
        dialog_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in dialog])

        summary = await asyncio.to_thread(summary_agent.chat, dialog_text, None)

        image_prompt = await asyncio.to_thread(
            image_prompt_agent.chat,
            f"Создай промпт для изображения на основе этого рассказа о дне:\n\n{summary}",
            None
        )

        image_data = await image_generator.generate_and_download(image_prompt)

        try:
            await wait_msg.delete()
        except Exception:
            pass

        if image_data:
            photo_file = BufferedInputFile(image_data, filename="summary.jpg")
            await message.answer_photo(
                photo=photo_file,
                caption=f"*Итог дня:*\n\n{summary}",
                parse_mode="Markdown",
                reply_markup=get_summary_keyboard()
            )
        else:
            await message.answer(
                f"*Итог дня:*\n\n{summary}",
                parse_mode="Markdown",
                reply_markup=get_summary_keyboard()
            )
    except Exception as e:
        logging.error(f"Ошибка в /finish: {e}")
        try:
            await wait_msg.delete()
        except Exception:
            pass
        await message.answer("Не удалось подвести итог. Попробуй ещё раз позже")


@router.callback_query(F.data == "save_summary")
async def save_summary(callback: CallbackQuery):
    user_id = callback.from_user.id

    await clear_dialog(user_id)
    await save_all_backups()

    await callback.answer("Запись сохранена!")  # заглушка
    await callback.message.edit_reply_markup(reply_markup=None)


@router.callback_query(F.data == "edit_summary")
async def edit_summary(callback: CallbackQuery):
    await callback.answer("Функция изменения будет добавлена позже")
    await callback.message.edit_reply_markup(reply_markup=None)
