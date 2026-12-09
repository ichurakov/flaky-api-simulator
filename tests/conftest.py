import asyncio
import os
from pathlib import Path

import pytest
import pytest_asyncio
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.database import build_async_engine_url
from app.models.base import Base
from app.models.models import History


class TestDbConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="APP_",
        env_file=".env",
        secrets_dir="/run/secrets" if Path("/run/secrets").is_dir() else None,
        env_ignore_empty=True,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    test_db_host: str = "localhost"
    test_db_port: int = 5433
    test_db_name: str = "test-db"
    test_db_user: str = "test-db-user"
    test_db_password: str = "test-db-password"


@pytest.fixture(scope="session")
def event_loop_policy() -> asyncio.AbstractEventLoopPolicy:
    return asyncio.WindowsSelectorEventLoopPolicy()


@pytest.fixture(scope="session", autouse=True)
def test_db_env() -> None:
    config = TestDbConfig()

    os.environ["APP_DB_HOST"] = config.test_db_host
    os.environ["APP_DB_PORT"] = str(config.test_db_port)
    os.environ["APP_DB_NAME"] = config.test_db_name
    os.environ["APP_DB_USER"] = config.test_db_user
    os.environ["APP_DB_PASSWORD"] = config.test_db_password


@pytest_asyncio.fixture(scope="function")
async def engine():
    db_url = build_async_engine_url(
        host=os.environ["APP_DB_HOST"],
        port=int(os.environ["APP_DB_PORT"]),
        user=os.environ["APP_DB_USER"],
        password=os.environ["APP_DB_PASSWORD"],
        db_name=os.environ["APP_DB_NAME"],
    )

    engine = create_async_engine(
        db_url,
        echo=False,
        poolclass=NullPool,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    try:
        yield engine
    finally:
        await engine.dispose()


@pytest.fixture(scope="function")
def session_factory(engine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )


@pytest_asyncio.fixture(scope="function")
async def session(session_factory: async_sessionmaker[AsyncSession]) -> AsyncSession:
    async with session_factory() as session:
        await session.execute(delete(History))
        await session.commit()
        yield session