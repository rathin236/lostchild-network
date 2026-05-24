"""LangGraph workflow wiring the four MVP agents.

Flow:
    intake -> risk -> escalation

The tip-triage agent is invoked from a separate entry point (`run_tip_flow`)
because tips arrive after a case exists and run on their own short pipeline.

Stubbed agents (identity, cctv, geospatial, social, vehicle, ethics) will be
inserted between intake and risk once they're implemented.
"""
from __future__ import annotations

from typing import Any
from uuid import UUID

from langgraph.graph import END, StateGraph
from typing_extensions import TypedDict

from src.agents import (
    AgentContext,
    AgentOutput,
    CaseIntakeAgent,
    HumanEscalationAgent,
    RiskAssessmentAgent,
    TipTriageAgent,
)
from src.audit.logger import AuditLogger


class CaseState(TypedDict, total=False):
    case_id: str
    caller_id: str
    raw_report: str
    case: dict[str, Any]
    trace: list[AgentOutput]


async def _intake_node(state: CaseState) -> CaseState:
    agent = CaseIntakeAgent()
    ctx = AgentContext(
        case_id=UUID(state["case_id"]),
        caller_id=state["caller_id"],
        payload={"raw_report": state.get("raw_report", "")},
    )
    out = await agent.run(ctx)
    AuditLogger().record(out, case_id=state["case_id"])
    return {
        "case": out.payload,
        "trace": [*state.get("trace", []), out],
    }


async def _risk_node(state: CaseState) -> CaseState:
    agent = RiskAssessmentAgent()
    ctx = AgentContext(
        case_id=UUID(state["case_id"]),
        caller_id=state["caller_id"],
        payload={"case": state.get("case", {})},
        trace=state.get("trace", []),
    )
    out = await agent.run(ctx)
    AuditLogger().record(out, case_id=state["case_id"])
    return {"trace": [*state.get("trace", []), out]}


async def _escalation_node(state: CaseState) -> CaseState:
    agent = HumanEscalationAgent()
    ctx = AgentContext(
        case_id=UUID(state["case_id"]),
        caller_id=state["caller_id"],
        payload={"case": state.get("case", {})},
        trace=state.get("trace", []),
    )
    out = await agent.run(ctx)
    AuditLogger().record(out, case_id=state["case_id"])
    return {"trace": [*state.get("trace", []), out]}


def build_case_graph():
    g = StateGraph(CaseState)
    g.add_node("intake", _intake_node)
    g.add_node("risk", _risk_node)
    g.add_node("escalation", _escalation_node)
    g.set_entry_point("intake")
    g.add_edge("intake", "risk")
    g.add_edge("risk", "escalation")
    g.add_edge("escalation", END)
    return g.compile()


async def run_case_intake_flow(
    *, case_id: str, caller_id: str, raw_report: str
) -> list[AgentOutput]:
    graph = build_case_graph()
    final = await graph.ainvoke(
        {"case_id": case_id, "caller_id": caller_id, "raw_report": raw_report, "trace": []}
    )
    return final.get("trace", [])


async def run_tip_flow(
    *, case_id: str, caller_id: str, tip: dict[str, Any], case: dict[str, Any]
) -> AgentOutput:
    agent = TipTriageAgent()
    ctx = AgentContext(
        case_id=UUID(case_id),
        caller_id=caller_id,
        payload={"tip": tip, "case": case},
    )
    out = await agent.run(ctx)
    AuditLogger().record(out, case_id=case_id)
    return out
