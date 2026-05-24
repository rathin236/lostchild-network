# Agent contracts

Every agent in this system implements the same shape:

```python
class Agent(Protocol):
    name: str
    requires_authorization: bool

    async def run(self, ctx: AgentContext) -> AgentOutput: ...
```

`AgentOutput` always carries:

```
{
  "agent": str,
  "status": "ok" | "incomplete" | "blocked",
  "confidence": float,   # 0.0–1.0
  "reasons": [str],      # human-readable justification
  "payload": <agent-specific>,
  "requires_human": bool,
  "timestamp": ISO-8601,
  "audit_id": uuid
}
```

## MVP agents (real)

### Case Intake Agent
- **In:** raw intake form (free-text + structured).
- **Out:** validated `CaseFile`. `status="incomplete"` if photo or guardian info missing.
- **LLM use:** structured extraction from free-text descriptions.

### Risk Assessment Agent
- **In:** `CaseFile`, current weather, time elapsed.
- **Out:** `{level, factors[], recommendation}`.
- **Logic:** rule-based scoring; LLM only for natural-language `recommendation`.
- **Never** downgrades risk below a hard floor based on age + time elapsed.

### Tip Triage Agent
- **In:** tip submission (text + optional image meta + location).
- **Out:** `{category, priority, dedupe_id, requires_human}`.
- **LLM use:** classification + dedupe candidate generation.

### Human Escalation Agent
- **In:** ranked leads from supervisor + risk score + responder roster.
- **Out:** `EvidencePacket` enqueued in the human approval queue. Does **not** send notifications in MVP.

## Stubbed agents (return canned data)

Each stub:
- Returns `confidence=0.0` and `status="incomplete"` unless explicitly demo-seeded.
- Logs to audit with `stub=true`.
- UI renders a red banner whenever a stub appears in a case trace.

Stubs:
- Identity Verification Agent
- CCTV Analysis Agent
- Geospatial Movement Agent (basic radius works; real isochrone is stubbed)
- Social Signal Agent
- Vehicle Detection Agent
- Ethics & Audit Agent (basic log writer only)

## Rules every agent must follow

1. **Never persist directly.** Return typed output; the graph persists.
2. **Confidence is required.** No output without a numeric confidence.
3. **No final actions.** Every action that affects the real world goes through Human Escalation.
4. **Audit every call.** The graph writes an audit row before and after each invocation — agents do not write their own audit rows.
5. **Explainability over accuracy.** Prefer a 70%-confidence answer with 5 reasons over a 95%-confidence black-box answer.
