from __future__ import annotations

from src.agents.base import AgentContext, AgentOutput


class HumanEscalationAgent:
    """Builds an evidence packet for an authorized human responder.

    MVP: does NOT deliver notifications. It enqueues the packet in the
    human-approval queue, which the dashboard polls. A responder must click
    'approve' for any downstream action.
    """

    name = "human_escalation"
    requires_authorization = True

    async def run(self, ctx: AgentContext) -> AgentOutput:
        case = ctx.payload.get("case", {})
        trace_summary = [
            {
                "agent": o.agent,
                "status": o.status,
                "confidence": o.confidence,
                "requires_human": o.requires_human,
                "reasons": o.reasons,
            }
            for o in ctx.trace
        ]

        risk = next(
            (o.payload for o in ctx.trace if o.agent == "risk_assessment"),
            {"level": "unknown"},
        )

        packet = {
            "case_id": str(ctx.case_id),
            "child": {
                "name": case.get("child_name"),
                "age": case.get("age"),
                "last_seen_location": case.get("last_seen_location"),
                "last_seen_at": case.get("last_seen_at"),
                "clothing": case.get("clothing"),
            },
            "risk": risk,
            "agent_trace": trace_summary,
            "recommended_recipients": _recipients_for_risk(risk.get("level", "low")),
        }

        return AgentOutput(
            agent=self.name,
            status="ok",
            confidence=1.0,
            reasons=["evidence packet assembled — awaiting human approval"],
            payload=packet,
            requires_human=True,
        )


def _recipients_for_risk(level: str) -> list[str]:
    base = ["case_coordinator"]
    if level in ("high", "critical"):
        return base + ["duty_officer", "transit_security", "hospital_liaison"]
    if level == "moderate":
        return base + ["duty_officer"]
    return base
