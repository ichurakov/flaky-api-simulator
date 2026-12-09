from typing import Any

from fastapi import status

from app.schema.random_result import RandomResult
from app.service.random_response_service import RandomResponseService


class RandomResponseServiceV2(RandomResponseService):

    async def _get_impl(self, input_id: int) -> RandomResult:
        result = await super()._get_impl(input_id)
        if result.status_code == status.HTTP_200_OK:
            result.message = f"{result.message} and additional data for v2"
        return result

    async def _post_impl(self, input_id: int, payload: dict[str, Any]) -> RandomResult:
        result = await super()._post_impl(input_id, payload)
        if result.status_code == status.HTTP_200_OK:
            result.message = f"{result.message} and additional data for v2"
        return result
