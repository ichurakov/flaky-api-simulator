from dependency_injector import containers, providers

from app.repository.history_repository import HistoryRepository
from app.service.random_delay_service import RandomDelayService
from app.service.random_response_service import RandomResponseService
from app.service.random_response_service_v2 import RandomResponseServiceV2
from app.core.database import init_db_engine, init_session_factory
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker
from app.core.config import AppConfig


class Container(containers.DeclarativeContainer):
    # container config settings
    # config = providers.Configuration()

    config: AppConfig = providers.Singleton(AppConfig)

    db_engine: providers.Resource[AsyncEngine] = providers.Resource(
        init_db_engine,
        host=config.provided.db_host,
        port=config.provided.db_port,
        user=config.provided.db_user,
        password=config.provided.db_password,
        db_name=config.provided.db_name,

        # container config settings
        # host=config.db_host,
        # port=config.db_port.as_int(),
        # user=config.db_user,
        # password=config.db_password,
        # db_name=config.db_name,
    )

    db_session_factory: providers.Resource[async_sessionmaker] = providers.Resource(
        init_session_factory,
        engine=db_engine,
    )

    history_repository_factory = providers.Factory(HistoryRepository,  session=providers.Dependency())

    random_delay_service = providers.Singleton(
        RandomDelayService,
        max_delay_sec=config.provided.max_delay

        # container config settings
        # max_delay_sec=config.max_delay.as_float()
    )

    random_response_service = providers.Singleton(
        RandomResponseService,
        random_delay_service=random_delay_service,
        fail_rate=config.provided.fail_rate,
        history_repository_factory = history_repository_factory.provider,

        # container config settings
        # fail_rate=config.fail_rate.as_float(),
    )

    random_response_service_v2 = providers.Singleton(
        RandomResponseServiceV2,
        random_delay_service=random_delay_service,
        fail_rate=config.provided.fail_rate,
        history_repository_factory=history_repository_factory.provider,

        # container config settings
        # fail_rate=config.fail_rate.as_float(),
    )

    random_response_service_map = providers.Dict(
        v1=random_response_service,
        v2=random_response_service_v2,
    )
