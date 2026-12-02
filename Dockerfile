FROM ghcr.io/astral-sh/uv:0.13.12@sha256:9a080616fc96583cc7014041433121eec66b0e00d255a25b4d9ba81397716fbb AS uv

FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS build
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

FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
LABEL org.opencontainers.image.source="https://github.com/nijel/website"
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    GRANIAN_BLOCKING_THREADS=4 \
    CIHAR_DATA_DIR=/data
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 tzdata \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system --gid 10001 django \
    && useradd --system --uid 10001 --gid django --no-create-home django \
    && install -d -o django -g django /data
COPY --from=build /opt/venv/ /opt/venv/
COPY --from=build /app/ /app/
USER django
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD ["python", "-c", "import http.client; conn = http.client.HTTPConnection('127.0.0.1', 8000, timeout=3); conn.request('GET', '/healthz'); response = conn.getresponse(); raise SystemExit(response.status != 200 or response.read(4) != b'ok\\n')"]
CMD ["granian", "--interface", "wsgi", "--host", "0.0.0.0", "--port", "8000", "--no-ws", "--access-log", "--respawn-failed-workers", "config.wsgi:application"]
