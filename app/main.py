import asyncio
import logging
from app.bot import bot, dp
from app.handlers import start, dialog, commands
from app.db.database import init_db
from app.utils.backup import restore_all_backups, save_all_backups
from app.utils.dialog_manager import get_dialog_snapshot

logging.basicConfig(level=logging.INFO)


async def periodic_backup(interval=60):
    while True:
        await asyncio.sleep(interval)
        try:
            snapshot = await get_dialog_snapshot()
            if snapshot:
                await save_all_backups()
        except Exception as e:
            logging.error(f"Ошибка в periodic_backup: {e}")


async def main():
    await init_db()

    await restore_all_backups()

    dp.include_router(start.router)
    dp.include_router(commands.router)
    dp.include_router(dialog.router)

    asyncio.create_task(periodic_backup())

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
