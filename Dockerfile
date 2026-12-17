FROM ghcr.io/astral-sh/uv:python3.12-trixie-slim AS builder
ARG RAILWAY_SERVICE_ID

RUN --mount=type=cache,id=s/${RAILWAY_SERVICE_ID}-builder-apt-cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,id=s/${RAILWAY_SERVICE_ID}-builder-apt-lists,target=/var/lib/apt/lists,sharing=locked \
    rm -f /etc/apt/apt.conf.d/docker-clean && \
    apt-get update && \
    apt-get install -y --no-install-recommends git

WORKDIR /code

ENV UV_NO_DEV=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

# Install the project's dependencies using the lockfile and settings
RUN --mount=type=cache,id=s/${RAILWAY_SERVICE_ID}-uv-cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project

COPY . .
RUN chmod +x entrypoint.sh manage.py rconweb/manage.py

RUN --mount=type=cache,id=s/${RAILWAY_SERVICE_ID}-uv-cache,target=/root/.cache/uv \
    uv sync --locked --no-editable && \
    rm -rf .git

FROM python:3.12-slim-trixie
ARG RAILWAY_SERVICE_ID

RUN --mount=type=cache,id=s/${RAILWAY_SERVICE_ID}-runtime-apt-cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,id=s/${RAILWAY_SERVICE_ID}-runtime-apt-lists,target=/var/lib/apt/lists,sharing=locked \
    rm -f /etc/apt/apt.conf.d/docker-clean && \
    apt-get update && \
    apt-get install -y --no-install-recommends cron logrotate procps

WORKDIR /code
COPY --from=builder /code /code

ENV PATH="/code/.venv/bin:$PATH"
