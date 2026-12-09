from collections.abc import AsyncGenerator, Generator

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, async_sessionmaker
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.core.config import AppConfig, load_raw_settings


def build_async_engine_url_from_config() -> str:
    raw_settings = load_raw_settings(AppConfig)
    return build_async_engine_url(host=raw_settings['db_host'], port=raw_settings['db_port'], user=raw_settings['db_user'], password=raw_settings['db_password'], db_name=raw_settings['db_name'])

def build_async_engine_url(host: str, port: int, user: str, password: str, db_name: str) -> str:
    return f'postgresql+asyncpg://{user}:{password}@{host}:{port}/{db_name}'

# def build_async_engine(**kwargs) -> AsyncEngine:
#     return create_async_engine(build_async_engine_url(), **kwargs)


# _db_url: str | None = None
# AsyncSessionLocal = async_sessionmaker[AsyncSession](class_=AsyncSession)


# def init_service_db_connection() -> None:
#     global _db_url
#     db_url = build_async_engine_url()
#     if db_url != _db_url:
#         AsyncSessionLocal.configure(bind=build_async_engine())
#         _db_url = db_url


async def init_db_engine(
        host: str,
        port: int,
        user: str,
        password: str,
        db_name: str,
) -> AsyncGenerator[AsyncEngine, None]:
    url = build_async_engine_url(host=host, port=port, user=user, password=password, db_name=db_name)
    engine = create_async_engine(
        url,
        echo=True,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )

    print(f"[DB] Engine created → {host}:{port}/{db_name}")
    yield engine
    await engine.dispose()
    print("[DB] Engine disposed, all connections closed")

def init_session_factory(
    engine: AsyncEngine,
) -> Generator[async_sessionmaker[AsyncSession], None, None]:
    factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )
    print("[DB] Session factory ready")
    yield factory
    print("[DB] Session factory closed")