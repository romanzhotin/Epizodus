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

    welcome_text = (
        f"Привет, {full_name}!\n\n"
        "Я — Эпизодус, твой персональный ИИ-дневник воспоминаний.\n\n"
        "Я помогу тебе запомнить каждый важный день. Просто рассказывай о событиях, эмоциях, встречах — "
        "я буду задавать уточняющие вопросы, чтобы мы вместе создали яркую картину дня.\n\n"
        "Когда ты будешь готов, я подведу итог, сгенерирую красивую иллюстрацию и даже придумаю заголовок. "
        "Все записи сохраняются в твой личный архив, который можно просмотреть в любой момент.\n\n"
        "Как начать:\n"
        "- Просто напиши мне что-нибудь о своём дне — и мы начнём диалог.\n"
        "- Если хочешь начать новый день — используй команду /new.\n"
        "- Когда расскажешь достаточно — отправь /finish, чтобы получить итог и картинку.\n\n"
        "Также я умею распознавать голосовые сообщения — можешь просто надиктовать свои мысли.\n\n"
        "Напиши /help, чтобы увидеть все команды.\n\n"
        "Жду твоих историй."
    )
    await message.answer(welcome_text)


@router.message(Command("help"))
async def cmd_help(message: Message, state: FSMContext):
    await state.clear()
    help_text = (
        "Список команд\n\n"
        "/start — начать работу с ботом (приветствие и регистрация)\n"
        "/help — показать это сообщение\n"
        "/new — начать новый день (очищает текущий диалог)\n"
        "/finish — подвести итог дня: получить конспект, заголовок и картинку\n"
        "/history — показать список всех сохранённых записей с заголовками\n"
        "/view <номер или дата> — посмотреть конкретную запись\n"
        "   Например: /view 1 — первая запись, /view 15.04.2025 — запись за дату\n\n"
        "Голосовые сообщения — просто отправь голосовое, я распознаю речь и отвечу.\n\n"
        "Совет: Чем больше деталей ты расскажешь, тем интереснее получится итог и картинка.\n\n"
        "Удачи в сохранении воспоминаний."
    )
    await message.answer(help_text)
