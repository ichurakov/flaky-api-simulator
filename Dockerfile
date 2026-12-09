ARG PY_BUILDER_VERSION=3.11
FROM python:${PY_BUILDER_VERSION}-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1

WORKDIR /app

# system packages for building dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential curl \
    && rm -rf /var/lib/apt/lists/*

# Poetry
ARG POETRY_VERSION=2.3.2
RUN curl -sSL https://install.python-poetry.org | python - --version ${POETRY_VERSION} \
    && ln -s /root/.local/bin/poetry /usr/local/bin/poetry

# copy files with the dependicies description only
COPY pyproject.toml poetry.lock ./

# export requirements.txt using Poetry built-in api + BuildKit caches
RUN --mount=type=cache,target=/root/.cache/pypoetry \
    --mount=type=cache,target=/root/.cache/pip \
    poetry self add poetry-plugin-export \
    && poetry export -f requirements.txt --output requirements.txt --without-hashes

# export debug requirements separately
RUN --mount=type=cache,target=/root/.cache/pypoetry \
    poetry export -f requirements.txt \
        --output requirements-debug.txt \
        --without-hashes \
        --with debug

# install deps into a separate venv
RUN --mount=type=cache,target=/root/.cache/pip \
    python -m venv /opt/venv \
    && /opt/venv/bin/python -m pip install --upgrade pip setuptools wheel \
    && /opt/venv/bin/pip install -r requirements.txt


# local development image (watch/reload)
FROM python:${PY_BUILDER_VERSION}-slim AS dev

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:${PATH}" \
    PYTHONPATH="/app/src"

WORKDIR /app

# copy main deps
COPY --from=builder /opt/venv /opt/venv

# instal debug deps
COPY --from=builder /app/requirements-debug.txt .
RUN /opt/venv/bin/pip install -r requirements-debug.txt

COPY src ./src
COPY alembic.ini ./alembic.ini
COPY migrations ./migrations

EXPOSE 8000
CMD ["python", "-m", "app.cli"]


# non-local environment: distroless runtime
FROM gcr.io/distroless/python3-debian12:nonroot AS prod

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:${PATH}" \
    PYTHONPATH="/app/src:/opt/venv/lib/python3.11/site-packages"

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv

COPY src ./src
COPY alembic.ini ./alembic.ini
COPY migrations ./migrations

EXPOSE 8000
CMD ["-m", "uvicorn", "app.main:app", "--host=0.0.0.0", "--port=8000"]
