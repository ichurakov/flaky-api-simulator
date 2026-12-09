from typing import Any

from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.container import Container
from app.core.dependencies import get_session
from app.service.random_response_service_v2 import RandomResponseServiceV2
from app.util.random_response_util import RandomResponseUtil

random_router = APIRouter(prefix="/random", tags=["random responses v2"])


@random_router.get("/{input_id}")
@inject
async def random_get(input_id: int, random_response_service: RandomResponseServiceV2 = Depends(
    Provide[Container.random_response_service_v2]), session: AsyncSession = Depends(get_session)) -> JSONResponse:
    response = await random_response_service.get(input_id, session)
    return RandomResponseUtil.create_json_response(response, 2)


@random_router.post("/{input_id}")
@inject
async def random_post(input_id: int, payload: dict[str, Any],
                      random_response_service: RandomResponseServiceV2 = Depends(
                          Provide[Container.random_response_service_v2]), session: AsyncSession = Depends(get_session)) -> JSONResponse:
    response = await random_response_service.post(input_id, payload, session)
    return RandomResponseUtil.create_json_response(response, 2)
