"""Shared Pydantic shapes. Mirror `schemas.ts`."""
from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

RiskLevel = Literal["low", "moderate", "high", "critical"]
AgentStatus = Literal["ok", "incomplete", "blocked"]
TipCategory = Literal[
    "urgent", "credible", "duplicate", "low_quality", "misinformation", "needs_review"
]


class CaseFile(BaseModel):
    child_name: str | None = None
    age: int | None = None
    clothing: str | None = None
    last_seen_location: str | None = None
    last_seen_at: datetime | None = None
    medical_conditions: list[str] = Field(default_factory=list)
    custody_concerns: bool = False
    missing_fields: list[str] = Field(default_factory=list)


class RiskScore(BaseModel):
    level: RiskLevel
    score: int
    recommendation: str


class TipClassification(BaseModel):
    category: TipCategory
    priority: int
    dedupe_id: str
    reasons: list[str] = Field(default_factory=list)


class EvidencePacket(BaseModel):
    case_id: UUID
    child: dict
    risk: RiskScore | None = None
    agent_trace: list[dict] = Field(default_factory=list)
    recommended_recipients: list[str] = Field(default_factory=list)
