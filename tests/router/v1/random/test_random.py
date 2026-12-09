import datetime as dt
from unittest.mock import AsyncMock

import pytest
from dependency_injector import providers
from fastapi import FastAPI
from fastapi.testclient import TestClient

import app.router.v1.random.random as random_router_module
from app.core.container import Container
from app.core.dependencies import get_session
from app.schema.random_result import RandomResult


@pytest.fixture
def session() -> object:
    return object()


@pytest.fixture
def random_response_service() -> AsyncMock:
    service = AsyncMock()
    service.get = AsyncMock()
    return service


@pytest.fixture
def app(session: object, random_response_service: AsyncMock) -> FastAPI:
    container = Container()
    container.random_response_service.override(
        providers.Object(random_response_service)
    )

    app = FastAPI()
    app.container = container
    app.include_router(random_router_module.random_router, prefix="/v1")

    async def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session
    container.wire(modules=[random_router_module])

    yield app

    app.dependency_overrides.clear()
    container.unwire()


@pytest.mark.parametrize(
    ("service_result", "expected_status", "expected_message", "expected_delay_ms"),
    [
        (
            RandomResult(
                status_code=200,
                message="Successfully processed GET request for id = 42",
                requested_at=dt.datetime(2026, 1, 1, 12, 0, 0, tzinfo=dt.timezone.utc),
                responded_at=dt.datetime(2026, 1, 1, 12, 0, 1, tzinfo=dt.timezone.utc),
            ),
            200,
            "Successfully processed GET request for id = 42",
            1000.0,
        ),
        (
            RandomResult(
                status_code=400,
                message="Random failure for id = 42",
                requested_at=dt.datetime(2026, 1, 1, 12, 0, 0, tzinfo=dt.timezone.utc),
                responded_at=dt.datetime(2026, 1, 1, 12, 0, 0, 500000, tzinfo=dt.timezone.utc),
            ),
            400,
            "Random failure for id = 42",
            500.0,
        ),
    ],
)
def test_random_get_returns_expected_response(
    app: FastAPI,
    session: object,
    random_response_service: AsyncMock,
    service_result: RandomResult,
    expected_status: int,
    expected_message: str,
    expected_delay_ms: float,
) -> None:
    random_response_service.get.return_value = service_result

    client = TestClient(app)
    response = client.get("/v1/random/42")

    assert response.status_code == expected_status
    assert response.json() == {
        "status_code": expected_status,
        "message": expected_message,
        "requested_at": service_result.requested_at.isoformat(),
        "responded_at": service_result.responded_at.isoformat(),
        "delay_ms": expected_delay_ms,
        "API version": 1,
    }
    random_response_service.get.assert_awaited_once_with(42, session)