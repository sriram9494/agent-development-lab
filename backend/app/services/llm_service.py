
"""
Reusable LLM service for interacting with locally hosted Ollama models.

This module provides a lightweight asynchronous interface for generating
responses using Ollama. It can be shared by multiple AI agents in the project.
"""

from typing import Optional

import httpx

from app.core.config import settings


class LLMService:
    """Send asynchronous text-generation requests to the configured Ollama API."""

    def __init__(self, model: Optional[str] = None) -> None:
        """
        Initialize the service using configured URL and model settings.

        Args:
            model: Optional model name override; defaults to the configured model.
        """
        self.base_url = settings.OLLAMA_BASE_URL.rstrip("/")
        self.model = model or settings.OLLAMA_MODEL

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Generate a response from the configured Ollama model.

        Args:
            prompt: User or agent prompt.
            system_prompt: Optional system-level instructions.
            temperature: Controls response randomness.
            max_tokens: Optional maximum number of generated tokens.

        Returns:
            Generated response text.

        Raises:
            ValueError: If ``max_tokens`` is provided and is less than one.
            httpx.HTTPError: If Ollama returns an error or cannot be reached.
        """
        options = {
            "temperature": temperature,
        }
        if max_tokens is not None:
            if max_tokens < 1:
                raise ValueError("max_tokens must be positive")
            options["num_predict"] = max_tokens

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": options,
        }

        if system_prompt:
            payload["system"] = system_prompt

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json=payload,
            )

        response.raise_for_status()

        result = response.json()
        return result.get("response", "").strip()


# Shared default client for application agents.
llm_service = LLMService()
