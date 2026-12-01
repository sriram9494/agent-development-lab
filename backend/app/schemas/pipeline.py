"""Request and response models for pipeline troubleshooting."""

from pydantic import BaseModel, Field, field_validator


class PipelineTroubleshootRequest(BaseModel):
    """Validate the error details submitted for pipeline diagnosis."""

    error_message: str = Field(min_length=1, max_length=4000)
    pipeline_name: str | None = Field(default=None, max_length=160)
    logs: str | None = Field(default=None, max_length=12000)

    @field_validator("error_message")
    @classmethod
    def error_message_must_not_be_blank(cls, value: str) -> str:
        """Trim surrounding whitespace and reject blank error descriptions."""
        value = value.strip()
        if not value:
            raise ValueError("Error message must not be blank")
        return value


class PipelineTroubleshootResponse(BaseModel):
    """Represent the diagnosis returned by the pipeline agent."""

    diagnosis: str