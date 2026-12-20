#!/bin/sh
set -e

# Start Ollama in the background
ollama serve &

# Wait for Ollama API to be ready
until curl -s http://localhost:11434/api/tags > /dev/null; do
  sleep 1
done

# Pull the model if not already present in the image
ollama pull "${OLLAMA_MODEL:-llama3.2}"

# Start FastAPI in the foreground (on localhost, Ollama is now reachable!)
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
