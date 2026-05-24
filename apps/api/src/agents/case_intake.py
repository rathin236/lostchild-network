from __future__ import annotations

from src.agents.base import AgentContext, AgentOutput
from src.llm import get_llm

_SCHEMA = {
    "type": "object",
    "properties": {
        "child_name": {"type": "string"},
        "age": {"type": "integer"},
        "clothing": {"type": "string"},
        "last_seen_location": {"type": "string"},
        "last_seen_at": {"type": "string", "description": "ISO-8601 timestamp"},
        "medical_conditions": {"type": "array", "items": {"type": "string"}},
        "custody_concerns": {"type": "boolean"},
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["child_name", "age", "missing_fields"],
}


class CaseIntakeAgent:
    name = "case_intake"
    requires_authorization = True

    async def run(self, ctx: AgentContext) -> AgentOutput:
        raw = ctx.payload.get("raw_report", "")
        if not raw:
            return AgentOutput(
                agent=self.name,
                status="incomplete",
                confidence=0.0,
                reasons=["no raw report provided"],
                requires_human=True,
            )

        llm = get_llm()
        result = await llm.structured(
            system=(
                "You extract structured missing-child case fields from a free-text report. "
                "Be conservative: if a field is not stated, omit it and list it in missing_fields. "
                "Never invent details. Never infer identity from speculation."
            ),
            user=raw,
            schema=_SCHEMA,
        )

        if result.get("_stub"):
            return AgentOutput(
                agent=self.name,
                status="incomplete",
                confidence=0.0,
                reasons=["LLM not configured — stub response"],
                stub=True,
                requires_human=True,
            )

        missing = result.get("missing_fields", [])
        return AgentOutput(
            agent=self.name,
            status="incomplete" if missing else "ok",
            confidence=0.7 if not missing else 0.4,
            reasons=(
                [f"missing fields: {', '.join(missing)}"] if missing
                else ["all required fields extracted"]
            ),
            payload=result,
            requires_human=bool(missing),
        )
