# Flaky API Simulator

A FastAPI service that simulates random response delays and HTTP failures and records response history in PostgreSQL.

Use it to exercise client retry, timeout, and error-handling logic against a versioned API.

## Run with Docker Compose

1. Copy `env.sample` to `.env` and update it so each setting appears once.

   ```dotenv
   APP_DB_HOST=db
   APP_DB_PORT=5432
   APP_DB_NAME=random_api
   APP_DB_USER=random_api
   APP_FAIL_RATE=0.2
   APP_MAX_DELAY=2.5
   ```

2. Create `secrets/APP_DB_PASSWORD` with a password for the local PostgreSQL database.
3. Start the development service. Compose starts PostgreSQL and runs the Alembic migrations before starting the API.

   ```sh
   docker compose up --build app
   ```

Open [Swagger UI](http://localhost:8000/docs) to try the endpoints.

## API

| Method | Path | Behavior |
| --- | --- | --- |
| GET | `/` | Returns a welcome message. |
| GET, POST | `/api/v1/random/{input_id}` | Uses the version 1 response. |
| GET, POST | `/api/v2/random/{input_id}` | Adds text to successful responses. |
| GET, POST | `/api/random/{input_id}` | Uses the version 1 service and sets the response version from the `api-version` header, which defaults to `1`. |

`input_id` is an integer. POST requests require a JSON object. Random endpoints simulate a delay of up to `APP_MAX_DELAY` seconds. GET chooses from predefined HTTP statuses. POST returns a simulated HTTP 500 response with probability `APP_FAIL_RATE` and HTTP 200 otherwise.

```sh
curl -i http://localhost:8000/api/v1/random/42
```

## Run tests

The test configuration uses the Windows asyncio event loop policy. On Windows, use Python 3.11 and Poetry. Add these settings to `.env` to start the separate PostgreSQL test database.

```dotenv
APP_TEST_DB_PORT=5433
APP_TEST_DB_NAME=test-db
APP_TEST_DB_USER=test-db-user
APP_TEST_DB_PASSWORD=test-db-password
```

```sh
docker compose up -d --wait test-db
poetry install --with test
poetry run pytest
```
