# The night watch captain. Build from the repo root:
#   docker build -f agent/Dockerfile -t nightwatch-agent .
# Runs as non-root and works with a read-only root filesystem.
FROM python:3.12-slim AS build
WORKDIR /src
COPY agent/pyproject.toml ./
COPY agent/nightwatch ./nightwatch
RUN pip install --no-cache-dir --prefix=/install .

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    NIGHTWATCH_MIGRATIONS=/app/migrations NIGHTWATCH_RUNBOOKS=/app/runbooks
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin nightwatch
WORKDIR /app
COPY --from=build /install /usr/local
COPY agent/migrations ./migrations
COPY docs/runbooks ./runbooks
USER 10001
EXPOSE 8080
CMD ["uvicorn", "nightwatch.main:app", "--host", "0.0.0.0", "--port", "8080", "--no-server-header"]
