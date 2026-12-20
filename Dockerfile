FROM node:22-alpine AS frontend-build

WORKDIR /frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_NAME="Agent Development Lab" \
    KNOWLEDGE_DIR=/app/data/knowledge \
    CHROMA_PERSIST_DIR=/app/data/chroma \
    OLLAMA_BASE_URL="http://host.docker.internal:11434"

WORKDIR /app


# 3. Install Python dependencies (placed after Ollama so code/req changes don't re-pull the model)
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy backend, built frontend, and knowledge data
COPY backend/app ./app
COPY backend/data ./data
COPY --from=frontend-build /frontend/dist ./app/static

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=3)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
