import asyncio
from app.bot import bot, dp
from app.handlers import start
from app.db.database import init_db


async def main():
    await init_db()
    dp.include_router(start.router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
