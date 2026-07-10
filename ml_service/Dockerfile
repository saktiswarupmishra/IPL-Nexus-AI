FROM python:3.11-slim

LABEL maintainer="IPL Intelligence Hub"
LABEL description="ML Service for cricket match predictions"

# System deps for ML packages (xgboost, mlflow, scikit-learn)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        gcc g++ cmake \
        libffi-dev libgomp1 && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create saved_models directory
RUN mkdir -p saved_models

EXPOSE 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8001/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
