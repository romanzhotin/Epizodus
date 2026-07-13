from datetime import datetime, date
from sqlalchemy import select, desc, func
from app.db.database import AsyncSessionLocal
from app.db.models import User, Entry


async def get_or_create_user(
        telegram_id: int,
        username: str | None = None,
        full_name: str | None = None
) -> User:
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()
        if user is None:
            user = User(
                telegram_id=telegram_id,
                username=username,
                full_name=full_name
            )
            session.add(user)
        else:
            if user.username != username:
                user.username = username
            if user.full_name != full_name:
                user.full_name = full_name
        await session.commit()
        await session.refresh(user)
        return user


async def save_entry(user_id: int, date: datetime, dialog_json: str, summary: str,
                     image_url: str | None = None, title: str | None = None) -> Entry:
    async with AsyncSessionLocal() as session:
        entry = Entry(
            user_id=user_id,
            date=date,
            dialog_json=dialog_json,
            summary=summary,
            image_url=image_url,
            title=title
        )
        session.add(entry)
        await session.commit()
        await session.refresh(entry)
        return entry


async def get_entries(user_id: int):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Entry).where(Entry.user_id == user_id).order_by(Entry.date)
        )
        return result.scalars().all()


async def get_entry_by_date(user_id: int, date: date):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Entry).where(
                Entry.user_id == user_id,
                func.date(Entry.date) == date
            )
        )
        return result.scalar_one_or_none()


async def get_entries_by_date(user_id: int, date: date):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Entry).where(
                Entry.user_id == user_id,
                func.date(Entry.date) == date
            ).order_by(Entry.date)
        )
        return result.scalars().all()


async def get_entry_by_id(entry_id: int) -> Entry | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Entry).where(Entry.id == entry_id)
        )
        return result.scalar_one_or_none()
