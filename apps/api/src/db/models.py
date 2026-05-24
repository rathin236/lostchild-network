from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Case(Base):
    __tablename__ = "cases"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    created_by: Mapped[str] = mapped_column(String(128))
    status: Mapped[str] = mapped_column(String(32), default="open")
    raw_report: Mapped[str] = mapped_column(Text)
    case_file: Mapped[dict] = mapped_column(JSON, default=dict)

    tips: Mapped[list["Tip"]] = relationship(back_populates="case", cascade="all,delete-orphan")
    traces: Mapped[list["AgentTrace"]] = relationship(back_populates="case", cascade="all,delete-orphan")


class Tip(Base):
    __tablename__ = "tips"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    case_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("cases.id"))
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    submitter: Mapped[str] = mapped_column(String(128))
    text: Mapped[str] = mapped_column(Text)
    classification: Mapped[dict] = mapped_column(JSON, default=dict)

    case: Mapped[Case] = relationship(back_populates="tips")


class AgentTrace(Base):
    __tablename__ = "agent_traces"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    case_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("cases.id"))
    agent: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16))
    confidence: Mapped[float] = mapped_column()
    requires_human: Mapped[bool] = mapped_column()
    stub: Mapped[bool] = mapped_column(default=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    reasons: Mapped[list] = mapped_column(JSON, default=list)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)

    case: Mapped[Case] = relationship(back_populates="traces")
