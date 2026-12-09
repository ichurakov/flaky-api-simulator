import random
from typing import Any, Callable, Awaitable, Optional

from dependency_injector.providers import Factory, Provider
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repository.history_repository import HistoryRepository
from app.schema.broken_len import BrokenLen
from app.schema.random_result import RandomResult
from app.service.random_delay_service import RandomDelayService
from app.util.date_util import utc_now
from app.util.status_util import StatusUtil


class RandomResponseService:

    def __init__(self, fail_rate: float, random_delay_service: RandomDelayService,
                 history_repository_factory: Provider[Factory[HistoryRepository]]):
        self._fail_rate = fail_rate
        self._random_delay_service = random_delay_service
        self._history_repository_factory = history_repository_factory

    async def get(self, input_id: int, session: AsyncSession) -> RandomResult:
        async def action() -> RandomResult:
            return await self._get_impl(input_id)

        return await self._run_with_timing_and_history(request_identifier=input_id, action=action, session=session)

    async def post(self, input_id: int, payload: dict[str, Any], session: AsyncSession) -> RandomResult:
        async def action() -> RandomResult:
            return await self._post_impl(input_id, payload)

        return await self._run_with_timing_and_history(request_identifier=input_id, action=action, session=session)

    async def _get_impl(self, input_id: int) -> RandomResult:
        await self._random_delay_service.do_random_delay()
        random_status = StatusUtil.get_random_http_status()

        if random_status == status.HTTP_200_OK:
            return RandomResult(
                status_code=random_status,
                message=f"Successfully processed GET request for id = {input_id}",
            )

        if random_status == status.HTTP_500_INTERNAL_SERVER_ERROR:
            bool(BrokenLen())

        return RandomResult(
            status_code=random_status,
            message=f"Random failure for id = {input_id}",
        )

    async def _post_impl(self, input_id: int, payload: dict[str, Any]) -> RandomResult:
        await self._random_delay_service.do_random_delay()

        if random.random() < self._fail_rate:
            return RandomResult(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                message=f"Random failure for id = {input_id}",
            )

        return RandomResult(
            status_code=status.HTTP_200_OK,
            message=f"successfully processed POST request for id = {input_id} and payload = {payload}",
        )

    async def _run_with_timing_and_history(
            self,
            *,
            request_identifier: int,
            action: Callable[[], Awaitable[RandomResult]],
            session: AsyncSession
    ) -> RandomResult:
        requested_at = utc_now()
        result: Optional[RandomResult] = None

        try:
            result = await action()
            return result
        finally:
            if result is not None:
                result.requested_at = requested_at
                result.responded_at = utc_now()
                repo: HistoryRepository = self._history_repository_factory(session=session)
                await repo.create(request_identifier, result)
