import json
import os
import logging
from app.config import BACKUP_FILE
from app.utils.dialog_manager import get_dialog_snapshot, dialogs

logger = logging.getLogger(__name__)


def load_all_backups():
    if not os.path.exists(BACKUP_FILE):
        return {}
    try:
        with open(BACKUP_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        merged = {}
        for key, messages in data.items():
            try:
                user_id = int(key)
            except (ValueError, TypeError):
                logger.warning(f"Некорректный ключ в бэкапе: {key}, пропускаем")
                continue
            if user_id in merged:
                merged[user_id].extend(messages)
            else:
                merged[user_id] = messages
        return merged
    except (json.JSONDecodeError, IOError) as e:
        logger.warning(f"Не удалось загрузить бэкап: {e}")
        return {}


async def save_all_backups():
    try:
        data = await get_dialog_snapshot()
        with open(BACKUP_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"Бэкап сохранён, пользователей: {len(data)}")
    except Exception as e:
        logger.error(f"Ошибка в сохранении бэкапа: {e}")

def restore_all_backups():
    data = load_all_backups()
    if data:
        dialogs.update(data)
        logger.info(f"Восстановлено {len(data)} диалогов")
    else:
        logger.info("Нет сохранённых диалогов для восстановления")
