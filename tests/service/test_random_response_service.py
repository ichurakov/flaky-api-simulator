import datetime as dt
from unittest.mock import AsyncMock, Mock, create_autospec, patch

import pytest
from hamcrest import assert_that, contains_string, equal_to

from app.repository.history_repository import HistoryRepository
from app.service.random_delay_service import RandomDelayService
from app.service.random_response_service import RandomResponseService


@pytest.fixture
def session() -> object:
    return object()


@pytest.fixture
def history_repo() -> HistoryRepository:
    repo = create_autospec(HistoryRepository, instance=True)
    repo.create = AsyncMock()
    return repo


@pytest.fixture
def history_repository_factory(history_repo: HistoryRepository) -> Mock:
    return Mock(return_value=history_repo)


@pytest.fixture
def random_delay_service() -> RandomDelayService:
    service = create_autospec(RandomDelayService, instance=True)
    service.do_random_delay = AsyncMock()
    return service


@pytest.fixture
def service(
        random_delay_service: RandomDelayService,
        history_repository_factory: Mock,
) -> RandomResponseService:
    return RandomResponseService(
        fail_rate=0.5,
        random_delay_service=random_delay_service,
        history_repository_factory=history_repository_factory,
    )


@pytest.mark.asyncio
async def test_get_returns_success_and_saves_history(
        monkeypatch: pytest.MonkeyPatch,
        service: RandomResponseService,
        random_delay_service: RandomDelayService,
        history_repo: HistoryRepository,
        history_repository_factory: Mock,
        session: object,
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

    assert_that(result.status_code, equal_to(200))
    assert_that(result.message, equal_to("Successfully processed GET request for id = 42"))
    assert_that(result.requested_at, equal_to(requested_at))
    assert_that(result.responded_at, equal_to(responded_at))

    random_delay_service.do_random_delay.assert_awaited_once_with()
    history_repository_factory.assert_called_once_with(session=session)
    history_repo.create.assert_awaited_once_with(42, result)


@pytest.mark.asyncio
async def test_get_returns_failure_and_saves_history(
        monkeypatch: pytest.MonkeyPatch,
        service: RandomResponseService,
        history_repo: HistoryRepository,
        history_repository_factory: Mock,
        session: object,
) -> None:
    requested_at = dt.datetime(2026, 1, 2, 10, 0, 0, tzinfo=dt.timezone.utc)
    responded_at = dt.datetime(2026, 1, 2, 10, 0, 0, 250000, tzinfo=dt.timezone.utc)
    timestamps = iter([requested_at, responded_at])

    monkeypatch.setattr(
        "app.service.random_response_service.utc_now",
        lambda: next(timestamps),
    )
    monkeypatch.setattr(
        "app.service.random_response_service.StatusUtil.get_random_http_status",
        lambda: 400,
    )

    result = await service.get(7, session)

    assert_that(result.status_code, equal_to(400))
    assert_that(result.message, equal_to("Random failure for id = 7"))
    assert_that(result.requested_at, equal_to(requested_at))
    assert_that(result.responded_at, equal_to(responded_at))

    history_repository_factory.assert_called_once_with(session=session)
    history_repo.create.assert_awaited_once_with(7, result)


@pytest.mark.asyncio
async def test_post_returns_success_and_saves_history(
        monkeypatch: pytest.MonkeyPatch,
        service: RandomResponseService,
        random_delay_service: RandomDelayService,
        history_repo: HistoryRepository,
        history_repository_factory: Mock,
        session: object,
) -> None:
    requested_at = dt.datetime(2026, 1, 3, 8, 30, 0, tzinfo=dt.timezone.utc)
    responded_at = dt.datetime(2026, 1, 3, 8, 30, 0, 500000, tzinfo=dt.timezone.utc)
    payload = {"name": "test", "value": 123}
    timestamps = iter([requested_at, responded_at])

    monkeypatch.setattr(
        "app.service.random_response_service.utc_now",
        lambda: next(timestamps),
    )
    monkeypatch.setattr(
        "app.service.random_response_service.random.random",
        lambda: 0.9,
    )

    result = await service.post(15, payload, session)

    assert_that(result.status_code, equal_to(200))
    assert_that(
        result.message,
        equal_to(f"successfully processed POST request for id = 15 and payload = {payload}"),
    )
    assert_that(result.requested_at, equal_to(requested_at))
    assert_that(result.responded_at, equal_to(responded_at))

    random_delay_service.do_random_delay.assert_awaited_once_with()
    history_repository_factory.assert_called_once_with(session=session)
    history_repo.create.assert_awaited_once_with(15, result)


@pytest.mark.asyncio
async def test_post_returns_500_and_saves_history(
        monkeypatch: pytest.MonkeyPatch,
        service: RandomResponseService,
        history_repo: HistoryRepository,
        history_repository_factory: Mock,
        session: object,
) -> None:
    requested_at = dt.datetime(2026, 1, 4, 9, 0, 0, tzinfo=dt.timezone.utc)
    responded_at = dt.datetime(2026, 1, 4, 9, 0, 0, 100000, tzinfo=dt.timezone.utc)
    timestamps = iter([requested_at, responded_at])

    monkeypatch.setattr(
        "app.service.random_response_service.utc_now",
        lambda: next(timestamps),
    )
    monkeypatch.setattr(
        "app.service.random_response_service.random.random",
        lambda: 0.1,
    )

    result = await service.post(99, {"payload": "x"}, session)

    assert_that(result.status_code, equal_to(500))
    assert_that(result.message, equal_to("Random failure for id = 99"))
    assert_that(result.requested_at, equal_to(requested_at))
    assert_that(result.responded_at, equal_to(responded_at))

    history_repository_factory.assert_called_once_with(session=session)
    history_repo.create.assert_awaited_once_with(99, result)


@pytest.mark.asyncio
@patch(
    "app.service.random_response_service.StatusUtil.get_random_http_status",
    return_value=500,
)
async def test_history_is_not_saved_when_get_impl_raises(
        monkeypatch: pytest.MonkeyPatch,
        service: RandomResponseService,
        history_repo: HistoryRepository,
        history_repository_factory: Mock,
        session: object,
) -> None:
    with pytest.raises(TypeError) as exception_info:
        await service.get(123, session)

    assert_that(str(exception_info.value), contains_string("'str' object cannot be interpreted as an integer"))
    history_repository_factory.assert_not_called()
    history_repo.create.assert_not_awaited()
