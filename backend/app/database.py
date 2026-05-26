from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import app_config

engine = create_async_engine(app_config.database_url, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Create tables and seed cold-start defaults."""
    from app.models.task import Task
    from app.models.subtask import Subtask
    from app.models.schedule import Schedule
    from app.models.reminder import Reminder
    from app.models.user_config import UserConfig
    from app.models.daily_review import DailyReview

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Seed default user config if empty
    from app.utils.defaults import DEFAULT_CONFIG

    async with async_session() as session:
        from app.models.user_config import UserConfig
        from sqlalchemy import select

        result = await session.execute(select(UserConfig).limit(1))
        if result.first() is None:
            for key, value in DEFAULT_CONFIG.items():
                session.add(UserConfig(key=key, value=value))
            await session.commit()
