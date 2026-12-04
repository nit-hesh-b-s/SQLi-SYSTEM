from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, field_validator


class EvaluateInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: UUID
    endpoint: str = Field(default="/search", pattern=r"^/[a-zA-Z0-9/_-]{0,100}$")
    http_method: Literal["GET", "POST"] = "GET"
    payload: str = Field(max_length=4096)

    @field_validator("payload")
    @classmethod
    def representable_payload(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("Payload must not contain NUL characters")
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise ValueError("Payload must contain valid Unicode text") from exc
        return value


class StatusPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["open", "triaged", "escalated", "closed", "false_positive"]
    row_version: int = Field(ge=1)


class IncidentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    alert_id: int = Field(gt=0)
