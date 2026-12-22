from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):

    message: str = Field(min_length=1, max_length=5000)
    timezone: str = "Asia/Kolkata"

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:

        if not value.strip():
            raise ValueError("Message cannot be empty")

        return value.strip()

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:

        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("Invalid timezone")

        return value


class ChatResponse(BaseModel):

    success: bool
    message: str
    data: list[dict[str, Any]]
    tools_executed: list[str]