"""Append-only audit logger.

MVP: writes JSONL to logs/audit.jsonl. Postgres-backed audit table is wired in
M3 — the interface here will not change.
"""
from __future__ import annotations

import json
from pathlib import Path
from threading import Lock

from src.agents.base import AgentOutput


class AuditLogger:
    _instance: "AuditLogger | None" = None
    _lock = Lock()

    def __new__(cls) -> "AuditLogger":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._init()
        return cls._instance

    def _init(self) -> None:
        self._dir = Path("logs")
        self._dir.mkdir(exist_ok=True)
        self._path = self._dir / "audit.jsonl"
        self._write_lock = Lock()

    def record(self, output: AgentOutput, *, case_id: str) -> None:
        row = {
            "case_id": case_id,
            "audit_id": str(output.audit_id),
            "agent": output.agent,
            "status": output.status,
            "confidence": output.confidence,
            "requires_human": output.requires_human,
            "stub": output.stub,
            "timestamp": output.timestamp.isoformat(),
            "reasons": output.reasons,
        }
        with self._write_lock:
            with self._path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
