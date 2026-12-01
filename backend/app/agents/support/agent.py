"""Generate customer support replies using the configured language model."""

from app.agents.support.prompts import SUPPORT_SYSTEM_PROMPT
from app.services.llm_service import llm_service


async def reply_to_support_message(message: str) -> str:
    """Generate a support reply for a customer's message.

    Args:
        message: Customer's question or description of their issue.

    Returns:
        A concise, empathetic support response.

    Raises:
        httpx.HTTPError: If the configured language model service fails.
    """
    return await llm_service.generate(
        prompt=message,
        system_prompt=SUPPORT_SYSTEM_PROMPT,
    )
