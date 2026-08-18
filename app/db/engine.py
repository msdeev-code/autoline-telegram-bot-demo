from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import config

engine = create_async_engine(config.db_url, echo=False, pool_pre_ping=True)

SessionMaker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
