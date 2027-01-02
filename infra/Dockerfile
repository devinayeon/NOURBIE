FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --shell /usr/sbin/nologin nourbie

COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /uvx /bin/

WORKDIR /app/services/api
COPY services/api/pyproject.toml services/api/uv.lock* ./
RUN uv sync --python 3.12 --no-dev --frozen

WORKDIR /app
COPY services/api /app/services/api
COPY data /app/data
COPY tools /app/tools
RUN chown -R nourbie:nourbie /app && chmod -R a+rX /app /opt/venv

USER nourbie
WORKDIR /app/services/api
EXPOSE 8000

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
