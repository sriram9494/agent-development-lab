"""Create the persistent Chroma collection used for pipeline knowledge."""

from pathlib import Path

import chromadb
from chromadb.api.models.Collection import Collection

from app.core.config import settings


def get_collection() -> Collection:
    """Return the shared pipeline knowledge collection."""
    persist_directory = Path(settings.CHROMA_PERSIST_DIR)
    persist_directory.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(persist_directory))
    return client.get_or_create_collection(
        name="pipeline_knowledge",
        metadata={"hnsw:space": "cosine"},
    )