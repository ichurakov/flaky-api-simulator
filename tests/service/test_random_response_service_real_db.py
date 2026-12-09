import datetime as dt
from unittest.mock import AsyncMock

import pytest
from hamcrest import assert_that, equal_to, not_none
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import History
from app.repository.history_repository import HistoryRepository
from app.service.random_response_service import RandomResponseService


@pytest.fixture
def random_delay_service() -> AsyncMock:
    service = AsyncMock()
    service.do_random_delay = AsyncMock()
    return service


@pytest.fixture
def history_repository_factory():
    def factory(*, session: AsyncSession) -> HistoryRepository:
        return HistoryRepository(session=session)

    return factory


@pytest.fixture
def service(
    random_delay_service: AsyncMock,
    history_repository_factory,
) -> RandomResponseService:
    return RandomResponseService(
        fail_rate=0.5,
        random_delay_service=random_delay_service,
        history_repository_factory=history_repository_factory,
    )


@pytest.mark.asyncio
async def test_get_saves_history_to_real_database(
    monkeypatch: pytest.MonkeyPatch,
    service: RandomResponseService,
    session: AsyncSession,
    random_delay_service: AsyncMock,
) -> None:
    requested_at = dt.datetime(2026, 1, 1, 12, 0, 0, tzinfo=dt.timezone.utc)
    responded_at = dt.datetime(2026, 1, 1, 12, 0, 1, tzinfo=dt.timezone.utc)
    timestamps = iter([requested_at, responded_at])

    monkeypatch.setattr(
        "app.service.random_response_service.utc_now",
        lambda: next(timestamps),
    )
    monkeypatch.setattr(
        "app.service.random_response_service.StatusUtil.get_random_http_status",
        lambda: 200,
    )

    result = await service.get(42, session)
    await session.commit()

    assert_that(result.status_code, equal_to(200))
    assert_that(result.requested_at, equal_to(requested_at))
    assert_that(result.responded_at, equal_to(responded_at))
    random_delay_service.do_random_delay.assert_awaited_once_with()

    db_result = await session.execute(
        select(History).where(History.request_identifier == 42)
    )
    history_entry = db_result.scalar_one_or_none()

    assert_that(history_entry, not_none())
    assert_that(history_entry.request_identifier, equal_to(42))
    assert_that(history_entry.http_status, equal_to(200))
    assert_that(history_entry.delay_ms, equal_to(1000.0))
    assert_that(history_entry.requested_at, equal_to(requested_at))
    assert_that(history_entry.responded_at, equal_to(responded_at))


@pytest.mark.asyncio
async def test_post_saves_history_to_real_database(
    monkeypatch: pytest.MonkeyPatch,
    service: RandomResponseService,
    session: AsyncSession,
    random_delay_service: AsyncMock,
) -> None:
    requested_at = dt.datetime(2026, 1, 2, 8, 30, 0, tzinfo=dt.timezone.utc)
    responded_at = dt.datetime(2026, 1, 2, 8, 30, 0, 500000, tzinfo=dt.timezone.utc)
    timestamps = iter([requested_at, responded_at])
    payload = {"name": "test", "value": 123}

    monkeypatch.setattr(
        "app.service.random_response_service.utc_now",
        lambda: next(timestamps),
    )
    monkeypatch.setattr(
        "app.service.random_response_service.random.random",
        lambda: 0.9,
    )

    result = await service.post(15, payload, session)
    await session.commit()

    assert_that(result.status_code, equal_to(200))
    assert_that(result.requested_at, equal_to(requested_at))
    assert_that(result.responded_at, equal_to(responded_at))
    random_delay_service.do_random_delay.assert_awaited_once_with()

    db_result = await session.execute(
        select(History).where(History.request_identifier == 15)
    )
    history_entry = db_result.scalar_one_or_none()

    assert_that(history_entry, not_none())
    assert_that(history_entry.request_identifier, equal_to(15))
    assert_that(history_entry.http_status, equal_to(200))
    assert_that(history_entry.delay_ms, equal_to(500.0))
    assert_that(history_entry.requested_at, equal_to(requested_at))
    assert_that(history_entry.responded_at, equal_to(responded_at))