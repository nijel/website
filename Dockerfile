FROM ghcr.io/astral-sh/uv:0.13.13@sha256:b22461f453ec935bce4a4c3f81f6a0b108868936a28d19ba268187a561bb27af AS uv

FROM python:3.15-slim-bookworm@sha256:46f18c1bf68ee65415df730482bc3084571008b50d27889f8333219ed2ea5f21 AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never \
    PATH=/opt/venv/bin:$PATH
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends gettext tzdata \
    && rm -rf /var/lib/apt/lists/*
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY LICENSE LEGACY-NOTICES.md manage.py ./
COPY config/ config/
COPY common/ common/
COPY website/ website/
COPY blog/ blog/
COPY posts/ posts/
COPY locale/ locale/
RUN python manage.py compilemessages \
    && python manage.py collectstatic --noinput

FROM python:3.15-slim-bookworm@sha256:46f18c1bf68ee65415df730482bc3084571008b50d27889f8333219ed2ea5f21
LABEL org.opencontainers.image.source="https://github.com/nijel/website"
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    GRANIAN_BLOCKING_THREADS=4 \
    CIHAR_DATA_DIR=/data
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl tzdata \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system --gid 10001 django \
    && useradd --system --uid 10001 --gid django --no-create-home django \
    && install -d -o django -g django /data
COPY --from=build /opt/venv/ /opt/venv/
COPY --from=build /app/ /app/
USER django
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD response="$(curl -fsS --noproxy '*' --max-time 3 --write-out '%{http_code} %{size_download}' \
        http://127.0.0.1:8000/healthz)" \
    && [ "$response" = "$(printf 'ok\n200 3')" ]
CMD ["python", "-m", "config.serve"]
