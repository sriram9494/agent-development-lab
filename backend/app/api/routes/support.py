"""Expose the customer support chat API endpoint."""

import logging

import httpx
from fastapi import APIRouter, HTTPException, status

from app.agents.support.agent import reply_to_support_message
from app.schemas.chat import SupportChatRequest, SupportChatResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/support", tags=["Support"])


@router.post("/chat", response_model=SupportChatResponse)
async def chat_with_support(request: SupportChatRequest) -> SupportChatResponse:
    """Generate a reply to a customer's support message.

    Args:
        request: Validated customer message.

    Returns:
        The generated support reply.

    Raises:
        HTTPException: If the language model service cannot be reached or fails.
    """
    try:
        reply = await reply_to_support_message(request.message)
    except httpx.HTTPError as error:
        logger.exception("Support chat request failed while calling Ollama")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The language model service is unavailable",
        ) from error

    return SupportChatResponse(reply=reply)