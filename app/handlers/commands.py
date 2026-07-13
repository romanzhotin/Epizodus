import asyncio
import logging
import json
import os
from datetime import datetime, date
from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, BufferedInputFile, \
    FSInputFile
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.enums import ChatAction
from app.utils.dialog_manager import clear_dialog, get_dialog
from app.utils.backup import save_all_backups
from app.ai.agents import summary_agent, image_prompt_agent, title_agent
from app.ai.image import get_image_generator
from app.states import ViewState
from app.db.crud import get_or_create_user, save_entry, get_entries, get_entry_by_date, get_entries_by_date, \
    get_entry_by_id

image_generator = get_image_generator()
router = Router()


def parse_date(date_str: str) -> date | None:
    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%Y.%m.%d",
        "%d.%m.%Y",
        "%Y/%m/%d",
        "%d/%m/%Y"
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    return None


@router.message(Command("new"))
async def cmd_new(message: Message, state: FSMContext):
    await state.clear()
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
async def cmd_finish(message: Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    dialog = await get_dialog(user_id)
    if not dialog:
        await message.answer("У тебя пока нет записей для подведения итогов. Напиши что-нибудь о своём дне")
        return

    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)

    wait_msg = await message.answer("Анализирую твой день...")
    try:
        dialog_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in dialog])
        summary = await asyncio.to_thread(summary_agent.chat, dialog_text, None)
        title = await asyncio.to_thread(title_agent.chat, summary, None)

        image_prompt = await asyncio.to_thread(
            image_prompt_agent.chat,
            f"Создай промпт для изображения на основе этого рассказа о дне:\n\n{summary}",
            None
        )

        await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.UPLOAD_PHOTO)

        image_data = await image_generator.generate_and_download(image_prompt)

        image_url = None
        if image_data:
            os.makedirs("images", exist_ok=True)
            filename = f"images/{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            with open(filename, "wb") as f:
                f.write(image_data)
            image_url = filename

        await state.update_data(
            dialog=dialog,
            summary=summary,
            image_url=image_url,
            title=title
        )

        try:
            await wait_msg.delete()
        except Exception:
            pass

        if image_data:
            photo_file = BufferedInputFile(image_data, filename="summary.jpg")
            await message.answer_photo(
                photo=photo_file,
                caption=f"{title}\n\n{summary}",
                reply_markup=get_summary_keyboard()
            )
        else:
            await message.answer(
                f"{title}\n\n{summary}",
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
async def save_summary(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    data = await state.get_data()
    dialog = data.get("dialog")
    summary = data.get("summary")
    image_url = data.get("image_url")
    title = data.get("title")

    if not dialog or not summary:
        await callback.answer("Нет данных для сохранения", show_alert=True)
        return

    db_user = await get_or_create_user(
        telegram_id=user_id,
        username=callback.from_user.username,
        full_name=callback.from_user.full_name
    )

    await save_entry(
        user_id=db_user.id,
        date=datetime.now(),
        dialog_json=json.dumps(dialog, ensure_ascii=False),
        summary=summary,
        image_url=image_url,
        title=title
    )

    await clear_dialog(user_id)
    await save_all_backups()
    await state.clear()

    await callback.answer("Запись сохранена в архив!")
    await callback.message.edit_reply_markup(reply_markup=None)


@router.callback_query(F.data == "edit_summary")
async def edit_summary(callback: CallbackQuery):
    await callback.answer("Функция изменения будет добавлена позже")
    await callback.message.edit_reply_markup(reply_markup=None)


@router.message(Command("history"))
async def cmd_history(message: Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    db_user = await get_or_create_user(telegram_id=user_id)
    entries = await get_entries(db_user.id)
    if not entries:
        await message.answer("У тебя пока нет сохранённых записей")
        return

    response = "Твои записи:\n\n"
    for i, entry in enumerate(entries, start=1):
        title = entry.title or "Без заголовка"
        response += f"{i}. {entry.date.strftime('%d.%m.%Y %H:%M')} — {title}\n"

    response += "\nЧтобы посмотреть запись, напиши:\n/view <номер> (например, /view 1)\nили /view <дата> (например, /view 15.04.2025)"
    await message.answer(response)


async def send_entry(message: Message, entry, prefix: str = ""):
    text = f"{entry.date.strftime('%d.%m.%Y %H:%M')}"
    if entry.title:
        text += f" — {entry.title}"
    if prefix:
        text += f" ({prefix})"
    text += f"\n\nКонспект:\n{entry.summary}"

    if entry.image_url:
        try:
            photo = FSInputFile(entry.image_url)
            await message.answer_photo(photo=photo, caption=text)
        except Exception:
            await message.answer(text + "\n\n(Фото не найдено)")
    else:
        await message.answer(text)


@router.message(Command("view"))
async def cmd_view(message: Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    args = message.text.split()
    if len(args) < 2:
        await message.answer("Укажи номер записи (например, /view 1) или дату (например, /view 15.04.2025)")
        return

    db_user = await get_or_create_user(telegram_id=user_id)

    if args[1].isdigit():
        index = int(args[1]) - 1
        entries = await get_entries(db_user.id)
        if index < 0 or index >= len(entries):
            await message.answer(f"Запись с номером {args[1]} не найдена")
            return
        entry = entries[index]
        await send_entry(message, entry)
        return

    date_obj = parse_date(args[1])
    if date_obj is None:
        await message.answer(
            "Неверный формат. Используй номер записи или дату в формате DD.MM.YYYY, DD-MM-YYYY")
        return

    entries_for_date = await get_entries_by_date(db_user.id, date_obj)
    if not entries_for_date:
        await message.answer(f"Записей за {args[1]} не найдено")
        return

    if len(entries_for_date) == 1:
        await send_entry(message, entries_for_date[0])
        return

    all_entries = await get_entries(db_user.id)
    date_entry_ids = [e.id for e in entries_for_date]
    all_entry_ids = [e.id for e in all_entries]

    response = f"Найдено {len(entries_for_date)} записей за {args[1]}:\n\n"
    for entry in entries_for_date:
        num = all_entry_ids.index(entry.id) + 1
        response += f"{num}. {entry.date.strftime('%H:%M')}\n"
    response += "\nВведи номер записи (из списка), чтобы посмотреть её"

    await state.update_data(
        date_entry_ids=date_entry_ids,
        all_entry_ids=all_entry_ids
    )
    await state.set_state(ViewState.waiting_for_entry_number)
    await message.answer(response)


@router.message(ViewState.waiting_for_entry_number, F.text)
async def handle_entry_number(message: Message, state: FSMContext):
    user_id = message.from_user.id
    text = message.text.strip()
    if not text.isdigit():
        await message.answer("Пожалуйста, введи номер записи (число)")
        return

    number = int(text)
    data = await state.get_data()
    date_entry_ids = data.get("date_entry_ids")
    all_entry_ids = data.get("all_entry_ids")

    if not date_entry_ids or not all_entry_ids:
        await message.answer("Что-то пошло не так. Попробуй снова /view с датой")
        await state.clear()
        return

    if number < 1 or number > len(all_entry_ids):
        await message.answer("Номер вне диапазона. Попробуй снова")
        return

    entry_id = all_entry_ids[number - 1]
    if entry_id not in date_entry_ids:
        await message.answer("Запись с таким номером не относится к выбранной дате. Попробуй снова")
        return

    entry = await get_entry_by_id(entry_id)
    if entry is None:
        await message.answer("Запись не найдена в базе")
        await state.clear()
        return

    await send_entry(message, entry)
    await state.clear()
