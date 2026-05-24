from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal, Protocol
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

Status = Literal["ok", "incomplete", "blocked"]


class AgentContext(BaseModel):
    """Everything an agent needs to run. Passed by the graph."""

    case_id: UUID
    caller_id: str
    payload: dict[str, Any] = Field(default_factory=dict)
    trace: list["AgentOutput"] = Field(default_factory=list)


class AgentOutput(BaseModel):
    agent: str
    status: Status
    confidence: float = Field(ge=0.0, le=1.0)
    reasons: list[str] = Field(default_factory=list)
    payload: dict[str, Any] = Field(default_factory=dict)
    requires_human: bool = False
    stub: bool = False
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    audit_id: UUID = Field(default_factory=uuid4)


class Agent(Protocol):
    name: str
    requires_authorization: bool

    async def run(self, ctx: AgentContext) -> AgentOutput: ...
