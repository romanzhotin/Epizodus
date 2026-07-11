import asyncio
# Глобальный словарь: ключ = user_id (int), значение = список сообщений
# Сообщение = {"role": "user" | "assistant", "content": "..."}
dialogs = {}
_dialogs_lock = asyncio.Lock()


async def add_message(user_id: int, role: str, content: str):
    async with _dialogs_lock:
        if user_id not in dialogs:
            dialogs[user_id] = []
        dialogs[user_id].append(
            {"role": role, "content": content}
        )


async def get_dialog(user_id: int):
    async with _dialogs_lock:
        return dialogs.get(user_id, []).copy()


async def clear_dialog(user_id: int):
    async with _dialogs_lock:
        if user_id in dialogs:
            del dialogs[user_id]


async def is_session_active(user_id: int) -> bool:
    async with _dialogs_lock:
        return user_id in dialogs
    
async def get_dialog_snapshot():
    async with _dialogs_lock:
        return dialogs.copy()
