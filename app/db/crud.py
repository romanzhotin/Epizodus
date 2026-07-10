from sqlalchemy import select
from app.db.database import AsyncSessionLocal
from app.db.models import User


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
