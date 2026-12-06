# The guards' hands. Build from the repo root:
#   docker build -f responder/Dockerfile -t nightwatch-responder .
FROM python:3.12-slim AS build
WORKDIR /src
COPY responder/pyproject.toml ./
COPY responder/nightwatch_responder ./nightwatch_responder
RUN pip install --no-cache-dir --prefix=/install .

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin nightwatch
COPY --from=build /install /usr/local
USER 10001
CMD ["kopf", "run", "-m", "nightwatch_responder.handler", "--standalone", "--namespace", "nightwatch", "--liveness=http://0.0.0.0:8080/healthz"]
