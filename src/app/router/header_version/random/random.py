from typing import Any

from fastapi import APIRouter, Depends, Header
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_random_response_service, get_session
from app.service.random_response_service import RandomResponseService
from app.util.random_response_util import RandomResponseUtil

random_router = APIRouter(prefix="/random", tags=["random responses - header versioning"])


@random_router.get("/{input_id}")
async def random_get(input_id: int, api_version: str = Header(default="1", alias="api-version"),
                     random_response_service: RandomResponseService = Depends(
                         get_random_response_service), session: AsyncSession = Depends(get_session)) -> JSONResponse:
    response = await random_response_service.get(input_id, session)
    return RandomResponseUtil.create_json_response(response, int(api_version))


@random_router.post("/{input_id}")
async def random_post(input_id: int, payload: dict[str, Any],
                      api_version: str = Header(default="1", alias="api-version"),
                      random_response_service: RandomResponseService = Depends(
                          get_random_response_service), session: AsyncSession = Depends(get_session)) -> JSONResponse:
    response = await random_response_service.post(input_id, payload, session)
    return RandomResponseUtil.create_json_response(response, int(api_version))
