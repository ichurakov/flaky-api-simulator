from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models.models import History
from app.schema.random_result import RandomResult


class HistoryRepository:

    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(self, request_identifier: int, dto: RandomResult) -> None:
        entry = History(
            request_identifier=request_identifier,
            body=dto.model_dump(mode="json"),
            http_status=dto.status_code,
            delay_ms=dto.delay_ms,
            requested_at=dto.requested_at,
            responded_at=dto.responded_at,
        )
        return self._session.add(entry)
