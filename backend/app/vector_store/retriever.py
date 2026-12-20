"""Index Markdown knowledge and retrieve relevant pipeline guidance."""

import hashlib
import logging
from pathlib import Path

import httpx

from app.core.config import settings
from app.vector_store.chroma_client import get_collection
from app.vector_store.embeddings import embed_texts

logger = logging.getLogger(__name__)


def _chunk_markdown(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    """Split Markdown into overlapping chunks without changing section text."""
    paragraphs = [paragraph.strip() for paragraph in text.split("\n\n") if paragraph.strip()]
    chunks: list[str] = []
    current = ""

    for paragraph in paragraphs:
        candidate = f"{current}\n\n{paragraph}".strip()
        if len(candidate) <= chunk_size:
            current = candidate
            continue

        if current:
            chunks.append(current)
        current = paragraph

        while len(current) > chunk_size:
            chunks.append(current[:chunk_size])
            current = current[-(len(current) - chunk_size):]
            if overlap and len(current) > overlap:
                current = current[-overlap:]

    if current:
        chunks.append(current)

    return chunks


async def retrieve_pipeline_knowledge(query: str, limit: int = 4) -> list[str]:
    """Retrieve relevant Markdown chunks for a pipeline troubleshooting query."""
    knowledge_directory = Path(settings.KNOWLEDGE_DIR)
    if not knowledge_directory.is_dir():
        return []

    try:
        collection = get_collection()

        for document_path in sorted(knowledge_directory.rglob("*.md")):
            text = document_path.read_text(encoding="utf-8")
            document_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
            existing = collection.get(
                where={"source": str(document_path)},
                include=["metadatas"],
            )
            existing_hashes = {
                metadata.get("document_hash")
                for metadata in (existing.get("metadatas") or [])
                if metadata
            }
            if existing_hashes == {document_hash}:
                continue

            if existing.get("ids"):
                collection.delete(ids=existing["ids"])

            chunks = _chunk_markdown(text)
            if not chunks:
                continue

            embeddings = await embed_texts(chunks)
            ids = [
                f"{document_hash}-{index}"
                for index in range(len(chunks))
            ]
            collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=chunks,
                metadatas=[
                    {
                        "source": str(document_path),
                        "document_hash": document_hash,
                    }
                    for _ in chunks
                ],
            )

        if collection.count() == 0:
            return []

        query_embeddings = await embed_texts([query])
        results = collection.query(
            query_embeddings=query_embeddings,
            n_results=min(limit, collection.count()),
            include=["documents"],
        )
        return results.get("documents", [[]])[0]
    except (httpx.HTTPError, ValueError) as error:
        logger.warning("Pipeline knowledge retrieval failed: %s", error)
        return []