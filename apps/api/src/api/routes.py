"""REST routes for the MVP.

Auth: MVP uses a dev header `X-Responder-Id`. Real OIDC + agency federation
is post-MVP. Every route requires the header.
"""
from __future__ import annotations

from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field

from src.graph.workflow import run_case_intake_flow, run_tip_flow

router = APIRouter(prefix="/v1")


def require_responder(x_responder_id: Annotated[str | None, Header()] = None) -> str:
    if not x_responder_id:
        raise HTTPException(401, "X-Responder-Id header required")
    return x_responder_id


# In-memory store for MVP M1/M2. Replaced by Postgres in M3.
_CASES: dict[str, dict] = {}
_TIPS: dict[str, list[dict]] = {}


class CreateCaseBody(BaseModel):
    raw_report: str = Field(min_length=10)


class SubmitTipBody(BaseModel):
    text: str = Field(min_length=3)


@router.post("/cases", status_code=201)
async def create_case(
    body: CreateCaseBody,
    responder_id: str = Depends(require_responder),
) -> dict:
    case_id = str(uuid4())
    trace = await run_case_intake_flow(
        case_id=case_id, caller_id=responder_id, raw_report=body.raw_report
    )
    case_payload = next((o.payload for o in trace if o.agent == "case_intake"), {})
    record = {
        "id": case_id,
        "created_by": responder_id,
        "raw_report": body.raw_report,
        "case_file": case_payload,
        "trace": [o.model_dump(mode="json") for o in trace],
    }
    _CASES[case_id] = record
    _TIPS[case_id] = []
    return record


@router.get("/cases/{case_id}")
async def get_case(case_id: str, responder_id: str = Depends(require_responder)) -> dict:
    case = _CASES.get(case_id)
    if not case:
        raise HTTPException(404, "case not found")
    return {**case, "tips": _TIPS.get(case_id, [])}


@router.get("/cases")
async def list_cases(responder_id: str = Depends(require_responder)) -> list[dict]:
    return list(_CASES.values())


@router.post("/cases/{case_id}/tips", status_code=201)
async def submit_tip(
    case_id: str,
    body: SubmitTipBody,
    responder_id: str = Depends(require_responder),
) -> dict:
    case = _CASES.get(case_id)
    if not case:
        raise HTTPException(404, "case not found")
    out = await run_tip_flow(
        case_id=case_id,
        caller_id=responder_id,
        tip={"text": body.text},
        case=case.get("case_file", {}),
    )
    record = {
        "id": str(uuid4()),
        "text": body.text,
        "submitter": responder_id,
        "classification": out.model_dump(mode="json"),
    }
    _TIPS[case_id].append(record)
    return record


@router.get("/cases/{case_id}/trace")
async def get_trace(case_id: str, responder_id: str = Depends(require_responder)) -> list[dict]:
    case = _CASES.get(case_id)
    if not case:
        raise HTTPException(404, "case not found")
    return case.get("trace", [])
