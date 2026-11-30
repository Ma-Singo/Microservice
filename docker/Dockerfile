# --- Build Stage -----
FROM ghcr.io/astral-sh/uv:python3.12-alpine AS builder

WORKDIR /app

ENV UV_COMPILE_BYTECODE=0 \
    UV_LINK_MODE=copy 

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project 

COPY . .
RUN uv sync --frozen --no-dev


FROM python:3.12-alpine

WORKDIR /app


COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app /app

RUN rm -rf /app/.venv/lib/python3.12/site-packages/pip* \
            /app/.venv/lib/python3.12/site-packages/setuptools* \
            /app/.venv/lib/python3.12/site-packages/wheel* \
            /app/.venv/bin/pip* \
            /app/.venv/bin/wheel* \
            /app/.venv/**/__pycache__ 

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"


EXPOSE 8000

CMD [ "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
 