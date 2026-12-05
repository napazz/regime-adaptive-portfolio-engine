FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production \
    HOST=0.0.0.0 \
    PORT=8080 \
    AUTO_OPEN_BROWSER=false \
    LOG_LEVEL=INFO

WORKDIR /app

# Install minimal system dependencies for scientific libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first for optimal Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application source, trained models, and dashboard assets
COPY config/ ./config/
COPY src/ ./src/
COPY dashboard/ ./dashboard/
COPY models/ ./models/
COPY data/ ./data/
COPY reports/ ./reports/
COPY main.py serve_dashboard.py ./

# Create non-root runtime user and ensure writable directories
RUN useradd --create-home --shell /bin/bash appuser && \
    mkdir -p /app/logs /app/reports && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request, sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/api/health', timeout=3).status == 200 else 1)"

CMD ["python", "serve_dashboard.py", "--host", "0.0.0.0", "--port", "8080", "--no-browser", "--env", "production"]
