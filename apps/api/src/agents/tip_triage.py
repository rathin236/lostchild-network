from __future__ import annotations

import hashlib

from src.agents.base import AgentContext, AgentOutput
from src.llm import get_llm

_SCHEMA = {
    "type": "object",
    "properties": {
        "category": {
            "type": "string",
            "enum": ["urgent", "credible", "duplicate", "low_quality", "misinformation", "needs_review"],
        },
        "priority": {"type": "integer", "minimum": 0, "maximum": 10},
        "reasons": {"type": "array", "items": {"type": "string"}},
        "matches_case_clothing": {"type": "boolean"},
        "matches_case_location": {"type": "boolean"},
    },
    "required": ["category", "priority", "reasons"],
}


class TipTriageAgent:
    name = "tip_triage"
    requires_authorization = True

    async def run(self, ctx: AgentContext) -> AgentOutput:
        tip = ctx.payload.get("tip", {})
        case = ctx.payload.get("case", {})
        text: str = tip.get("text", "")
        if not text:
            return AgentOutput(
                agent=self.name,
                status="incomplete",
                confidence=0.0,
                reasons=["empty tip"],
                requires_human=False,
            )

        llm = get_llm()
        result = await llm.structured(
            system=(
                "You classify public tips on a missing-child case. "
                "Be conservative: prefer 'needs_review' to a confident wrong label. "
                "Misinformation = inflammatory, accusatory, or fabricated claims. "
                "Do not output identifying info beyond what the case file already contains."
            ),
            user=(
                f"CASE: child age {case.get('age')}, last seen {case.get('last_seen_location')}, "
                f"wearing {case.get('clothing')}.\n\nTIP: {text}"
            ),
            schema=_SCHEMA,
        )

        dedupe_id = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

        if result.get("_stub"):
            return AgentOutput(
                agent=self.name,
                status="incomplete",
                confidence=0.0,
                reasons=["LLM not configured — stub response"],
                stub=True,
                requires_human=True,
                payload={"dedupe_id": dedupe_id},
            )

        category = result.get("category", "needs_review")
        priority = int(result.get("priority", 5))
        requires_human = category in ("urgent", "credible", "misinformation", "needs_review")

        return AgentOutput(
            agent=self.name,
            status="ok",
            confidence=0.6 if category == "needs_review" else 0.8,
            reasons=result.get("reasons", []),
            payload={**result, "dedupe_id": dedupe_id, "priority": priority},
            requires_human=requires_human,
        )
