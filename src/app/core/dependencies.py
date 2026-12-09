from typing import Any

from dependency_injector.wiring import Provider
from dependency_injector.wiring import inject, Provide
from fastapi import Depends
from fastapi import Header, HTTPException
from sqlalchemy.ext.asyncio import async_sessionmaker
from starlette import status

from app.core.container import Container


def make_versioned_dependency(map_provider: Provider[Any]):

    @inject
    async def dependency(
            api_version: str = Header(default="1"),
            service_map: dict = Depends(Provide[map_provider]),
    ):
        version_key = f"v{api_version}"

        if version_key not in service_map:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "error": "Unsupported API version",
                    "requested": api_version,
                    "supported": list(service_map.keys()),
                }
            )
        return service_map[version_key]

    return dependency


get_random_response_service = make_versioned_dependency(Container.random_response_service_map)


@inject
async def get_session(
    session_factory: async_sessionmaker = Depends(Provide[Container.db_session_factory]),
):

    async with session_factory() as session:
        try:
            yield session
            await session.commit()

        except Exception:
            await session.rollback()
            raise
