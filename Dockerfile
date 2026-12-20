FROM node:22-alpine AS frontend-build

WORKDIR /frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim

ARG OLLAMA_MODEL=llama3.2

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_NAME="Agent Development Lab" \
    OLLAMA_BASE_URL="http://127.0.0.1:11434" \
    OLLAMA_MODELS="/usr/share/ollama/.ollama/models"

WORKDIR /app

# 1. Install Ollama (requires curl, zstd, and ca-certificates)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl zstd ca-certificates \
    && curl -fsSL https://ollama.com | sh \
    && apt-get purge -y --auto-remove curl zstd \
    && rm -rf /var/lib/apt/lists/*

# 2. Pre-pull the model during build (cached layer unless OLLAMA_MODEL changes)
RUN ollama serve & \
    SERVER_PID=$! && \
    sleep 3 && \
    ollama pull "${OLLAMA_MODEL}" && \
    kill $SERVER_PID

# 3. Install Python dependencies (placed after Ollama so code/req changes don't re-pull the model)
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy backend, built frontend, and entrypoint
COPY backend/app ./app
COPY --from=frontend-build /frontend/dist ./app/static
COPY backend/entrypoint.sh ./entrypoint.sh
RUN chmod +x ./entrypoint.sh

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=3)"

ENTRYPOINT ["./entrypoint.sh"]
