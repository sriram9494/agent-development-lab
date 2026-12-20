"""Build pipeline context and request a concise diagnosis from the language model."""

from app.agents.pipeline.prompts import PIPELINE_SYSTEM_PROMPT
from app.services.llm_service import llm_service
from app.vector_store.retriever import retrieve_pipeline_knowledge


async def troubleshoot_pipeline(
    error_message: str,
    pipeline_name: str | None = None,
    logs: str | None = None,
) -> str:
    """Generate a diagnosis from a pipeline error and its optional execution context.

    Args:
        error_message: Error text reported by the failed pipeline.
        pipeline_name: Optional name identifying the affected pipeline.
        logs: Optional execution logs that may help explain the failure.

    Returns:
        A concise natural-language diagnosis and suggested checks.

    Raises:
        Errors from the configured language model service.
    """
    details = []
    if pipeline_name:
        details.append(f"Pipeline: {pipeline_name}")
    details.append(f"Error: {error_message}")
    if logs:
        details.append(f"Execution logs:\n{logs}")

    query = "\n".join(details)
    retrieved_context = await retrieve_pipeline_knowledge(query)
    if retrieved_context:
        details.append(
            "Relevant knowledge base context:\n"
            + "\n\n".join(retrieved_context)
        )

    return await llm_service.generate(
        prompt="\n\n".join(details),
        system_prompt=PIPELINE_SYSTEM_PROMPT,
        max_tokens=256,
    )
