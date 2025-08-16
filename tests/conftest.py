
import pytest
import pytest_asyncio
from httpx import AsyncClient

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.database import Base
from tests.insert_data_in_tables import insert_data

test_db_url = "postgresql+asyncpg://admin:my_super_password@127.0.0.1:5432/test_db"

test_engine = create_async_engine(url=test_db_url, echo=False)
test_async_session = async_sessionmaker(bind=test_engine, expire_on_commit=False, class_=AsyncSession)


@pytest_asyncio.fixture(autouse=True, scope="session")
async def create_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
        await insert_data(conn)
        await conn.commit()
    yield


@pytest.fixture()
async def client() -> AsyncClient:
    return AsyncClient(base_url='http://localhost')