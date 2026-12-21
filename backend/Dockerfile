FROM python:3.14-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV UV_PYTHON_DOWNLOADS=never
ENV UV_LINK_MODE=copy

COPY pyproject.toml uv.lock ./

RUN uv sync --locked --no-dev --no-install-project

COPY src/ ./src/

RUN uv sync --locked --no-dev --no-editable

FROM python:3.14-slim AS runtime



WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY alembic.ini ./
COPY alembic/ ./alembic/

ENV PATH="/app/.venv/bin:$PATH"

RUN groupadd --system appgroup \
    && useradd --system --gid appgroup appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "portfolio_backend.main:app", "--host", "0.0.0.0", "--port", "8000"]