# agent-development-lab
Hands-on AI Agent Development using Python, FastAPI, React, LangGraph, RAG, MCP, Ollama, and Vector Databases. Practical projects exploring LLM-powered applications, tool calling, and agentic workflows.

![alt text](image.png)

## Run the application in Docker

The root `Dockerfile` builds the React frontend and packages its static files
with the FastAPI backend in one image. Build and run it from the repository root:

```bash
docker build -t agent-development-lab .
docker run --rm --name agent-development-lab \
  -p 8000:8000 \
  --add-host=host.docker.internal:host-gateway \
  -e OLLAMA_BASE_URL=http://host.docker.internal:11434 \
  agent-development-lab
```

Open the frontend at <http://localhost:8000/ui/> and the backend health endpoint
at <http://localhost:8000/api/v1/health>. Ollama runs separately; the configured
URL lets the container reach an Ollama service on the Docker host.
