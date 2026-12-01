"""Request and response models for customer support chat."""

from pydantic import BaseModel, Field, field_validator


class SupportChatRequest(BaseModel):
    """Validate a customer message submitted to the support chat endpoint."""

    message: str = Field(min_length=1, max_length=4000)

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        """Trim surrounding whitespace and reject messages containing only spaces."""
        value = value.strip()
        if not value:
            raise ValueError("Message must not be blank")
        return value


class SupportChatResponse(BaseModel):
    """Represent the support agent's generated reply."""

    reply: str