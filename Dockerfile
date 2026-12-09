FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements-api.txt .
RUN python -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir -r requirements-api.txt

FROM python:3.12-slim
ENV PATH="/opt/venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 MODEL_PATH=/models/sentiment.joblib
WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY api ./api
COPY sentiment_app ./sentiment_app
COPY rag/__init__.py rag/schemas.py ./rag/
RUN useradd --create-home --uid 10001 appuser
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=15s CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
CMD ["uvicorn","api.main:app","--host","0.0.0.0","--port","8000"]
