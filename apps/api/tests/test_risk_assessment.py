from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from src.agents import RiskAssessmentAgent
from src.agents.base import AgentContext


def _iso_hours_ago(hours: float) -> str:
    return (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()


@pytest.mark.asyncio
async def test_young_child_two_hours_is_high():
    agent = RiskAssessmentAgent()
    ctx = AgentContext(
        case_id=uuid4(),
        caller_id="test",
        payload={"case": {"age": 9, "last_seen_at": _iso_hours_ago(2.5)}},
    )
    out = await agent.run(ctx)
    assert out.payload["level"] == "high"
    assert out.requires_human is True


@pytest.mark.asyncio
async def test_teen_short_time_is_low_or_moderate():
    agent = RiskAssessmentAgent()
    ctx = AgentContext(
        case_id=uuid4(),
        caller_id="test",
        payload={"case": {"age": 16, "last_seen_at": _iso_hours_ago(0.5)}},
    )
    out = await agent.run(ctx)
    assert out.payload["level"] in ("low", "moderate")


@pytest.mark.asyncio
async def test_age_missing_blocks():
    agent = RiskAssessmentAgent()
    ctx = AgentContext(case_id=uuid4(), caller_id="test", payload={"case": {}})
    out = await agent.run(ctx)
    assert out.status == "incomplete"
    assert out.requires_human is True
