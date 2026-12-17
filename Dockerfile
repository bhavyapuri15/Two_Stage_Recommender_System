FROM python:3.12.15-slim-bookworm@sha256:6a0e06f5ba0b373d051aabd3fffb9b873f27f9a2a3a14bcbe37dee6f0e3bbc70

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HM_ARTIFACT_DIR=/artifacts
WORKDIR /app
COPY requirements-serving.lock.txt ./
RUN python -m pip install --no-cache-dir -r requirements-serving.lock.txt
COPY pyproject.toml ./
COPY src ./src
COPY configs/serving.toml ./configs/serving.toml
RUN python -m pip install --no-deps --no-build-isolation . \
    && useradd --uid 10001 --create-home appuser
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"
CMD ["python", "-m", "uvicorn", "recsys.api:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--no-access-log"]
