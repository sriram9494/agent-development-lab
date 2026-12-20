#!/bin/sh



# Start FastAPI in the foreground (on localhost, Ollama is now reachable!)
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
