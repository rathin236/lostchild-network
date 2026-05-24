from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from src.agents.base import AgentContext, AgentOutput

RiskLevel = Literal["low", "moderate", "high", "critical"]


def _hours_since(iso: str | None) -> float:
    if not iso:
        return 0.0
    try:
        ts = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return 0.0
    return max(0.0, (datetime.now(timezone.utc) - ts).total_seconds() / 3600.0)


class RiskAssessmentAgent:
    """Rule-based risk scoring with a hard age + time floor.

    LLMs are intentionally not used to compute the score itself — only to
    phrase the recommendation. This keeps risk auditable and bias-resistant.
    """

    name = "risk_assessment"
    requires_authorization = True

    async def run(self, ctx: AgentContext) -> AgentOutput:
        case = ctx.payload.get("case", {})
        age = case.get("age")
        hours = _hours_since(case.get("last_seen_at"))
        medical: list[str] = case.get("medical_conditions") or []
        custody = bool(case.get("custody_concerns"))

        if age is None:
            return AgentOutput(
                agent=self.name,
                status="incomplete",
                confidence=0.0,
                reasons=["age is required for risk scoring"],
                requires_human=True,
            )

        factors: list[str] = []
        score = 0

        if age <= 5:
            score += 4
            factors.append(f"young child ({age}y)")
        elif age <= 10:
            score += 3
            factors.append(f"child ({age}y)")
        elif age <= 13:
            score += 2
            factors.append(f"pre-teen ({age}y)")
        else:
            score += 1
            factors.append(f"teen ({age}y)")

        if hours >= 24:
            score += 4
            factors.append(f"{hours:.0f}h elapsed")
        elif hours >= 6:
            score += 3
            factors.append(f"{hours:.0f}h elapsed")
        elif hours >= 2:
            score += 2
            factors.append(f"{hours:.0f}h elapsed")
        elif hours > 0:
            score += 1
            factors.append(f"{hours:.0f}h elapsed")

        if medical:
            score += 2
            factors.append(f"medical needs: {', '.join(medical)}")
        if custody:
            score += 2
            factors.append("custody concern flagged")

        if age <= 10 and hours >= 2:
            level: RiskLevel = "high"
        elif score >= 8:
            level = "critical"
        elif score >= 6:
            level = "high"
        elif score >= 3:
            level = "moderate"
        else:
            level = "low"

        return AgentOutput(
            agent=self.name,
            status="ok",
            confidence=0.85,
            reasons=factors,
            payload={
                "level": level,
                "score": score,
                "recommendation": (
                    "Escalate immediately to search coordinator."
                    if level in ("high", "critical")
                    else "Continue monitoring; reassess every 30 minutes."
                ),
            },
            requires_human=level in ("high", "critical"),
        )
