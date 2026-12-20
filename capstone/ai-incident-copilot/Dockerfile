# syntax=docker/dockerfile:1.7
ARG PYTHON_VERSION=3.12

# ---------- test stage: CI runs `docker build --target test` ----------
FROM python:${PYTHON_VERSION}-slim AS test
WORKDIR /src
COPY requirements.txt requirements-dev.txt ./
# DL3042: the pip cache lives in a BuildKit cache mount, so it never lands in a layer.
# hadolint ignore=DL3042
RUN --mount=type=cache,target=/root/.cache/pip pip install -r requirements-dev.txt
COPY app ./app
COPY tests ./tests
RUN python -m pytest -q

# ---------- builder: install deps into an isolated venv ----------
FROM python:${PYTHON_VERSION}-slim AS builder
RUN python -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH
WORKDIR /build
COPY requirements.txt .
# hadolint ignore=DL3042
RUN --mount=type=cache,target=/root/.cache/pip pip install -r requirements.txt

# ---------- runtime: no pip cache, no compilers, non-root, read-only friendly ----------
FROM python:${PYTHON_VERSION}-slim AS runtime
LABEL org.opencontainers.image.title="ai-incident-copilot" \
      org.opencontainers.image.description="LLM-assisted container incident diagnosis with secret redaction" \
      org.opencontainers.image.licenses="MIT"

ENV PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

COPY --from=builder /opt/venv /opt/venv
WORKDIR /srv
COPY --chown=10001:10001 app ./app

USER 10001
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/healthz').status == 200 else 1)"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
