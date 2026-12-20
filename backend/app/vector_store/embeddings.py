"""Create text embeddings with the configured Ollama embedding model."""

import httpx

from app.core.config import settings


async def embed_texts(texts: list[str]) -> list[list[float]]:
    """Create one embedding vector for each input text."""
    if not texts:
        return []

    async with httpx.AsyncClient(timeout=120.0) as client:
        base_url = settings.OLLAMA_BASE_URL.rstrip("/")
        response = await client.post(
            f"{base_url}/api/embed",
            json={
                "model": settings.OLLAMA_EMBEDDING_MODEL,
                "input": texts,
            },
        )

        if response.status_code == 404:
            openai_response = await client.post(
                f"{base_url}/v1/embeddings",
                json={
                    "model": settings.OLLAMA_EMBEDDING_MODEL,
                    "input": texts,
                },
            )
            if openai_response.status_code == 404:
                embeddings = []
                for text in texts:
                    legacy_response = await client.post(
                        f"{base_url}/api/embeddings",
                        json={
                            "model": settings.OLLAMA_EMBEDDING_MODEL,
                            "prompt": text,
                        },
                    )
                    legacy_response.raise_for_status()
                    embedding = legacy_response.json().get("embedding")
                    if not isinstance(embedding, list):
                        raise ValueError("Ollama returned an invalid embedding response")
                    embeddings.append(embedding)
                return embeddings

            openai_response.raise_for_status()
            data = openai_response.json().get("data")
            if not isinstance(data, list) or len(data) != len(texts):
                raise ValueError("Ollama returned an invalid embedding response")
            return [item["embedding"] for item in data]

        response.raise_for_status()
        result = response.json()
        embeddings = result.get("embeddings")
        if not isinstance(embeddings, list) or len(embeddings) != len(texts):
            raise ValueError("Ollama returned an invalid embedding response")
        return embeddings