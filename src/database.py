from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
    AsyncAttrs,
    AsyncSession
)
from sqlalchemy.orm import DeclarativeBase, declared_attr
from src.config import settings
from sqlalchemy import Column, Integer, String, DateTime, func

DATABASE_URL = settings.get_db_url()
print(f"Using DB URL: {DATABASE_URL}")

engine = create_async_engine(
    url=DATABASE_URL,
    pool_pre_ping=True,
    echo=True
)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

class Base(AsyncAttrs, DeclarativeBase):
    __abstract__ = True

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    @declared_attr
    def __tablename__(cls) -> str:
        return cls.__name__.lower() + 's'

async def get_session() -> AsyncSession:
    async with async_session_maker() as session:
        yield session

async def create_tables():
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("✅ Tables created successfully")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        raise

async def get_session() -> AsyncSession:
    async with async_session_maker() as session:
        yield session


async def create_tables():
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("Table created successfully")
    except Exception as e:
        print(f"Error creating tables: {e}")
        raise
