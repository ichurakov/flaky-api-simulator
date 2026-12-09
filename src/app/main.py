from app.core.container import Container
from app.router.header_version.random.random import random_router as header_random_router
from app.router.index import index_router
from app.router.v1.random.random import random_router as v1_random_router
from app.router.v2.random.random import random_router as v2_random_router
from dotenv import load_dotenv
from fastapi import FastAPI
from contextlib import asynccontextmanager
import os


@asynccontextmanager
async def lifespan(container: Container):
    await app.container.init_resources()
    yield
    await app.container.shutdown_resources()


def create_app() -> FastAPI:
    # for working with settings through the container
    # load_dotenv()

    container = Container()

    # for working with settings through the container
    # container.config.max_delay.from_env("APP_MAX_DELAY", required=True)
    # container.config.fail_rate.from_env("APP_FAIL_RATE", required=True)
    # container.config.db_host.from_env("APP_DB_HOST", required=True)
    # container.config.db_port.from_env("APP_DB_PORT", required=True)
    # container.config.db_name.from_env("APP_DB_NAME", required=True)
    # container.config.db_use.from_env("APP_DB_USER", required=True)
    # container.config.db_password.from_env("APP_DB_PASSWORD", required=True)

    container.wire(packages=["app.router"])

    fast_api_app = FastAPI(lifespan=lifespan)
    fast_api_app.container = container

    fast_api_app.include_router(index_router)
    fast_api_app.include_router(header_random_router, prefix="/api")
    fast_api_app.include_router(v1_random_router, prefix="/api/v1")
    fast_api_app.include_router(v2_random_router, prefix="/api/v2")
    return fast_api_app


app = create_app()
