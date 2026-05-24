// Shared TS shapes. Mirror `schemas.py`.

export type RiskLevel = "low" | "moderate" | "high" | "critical";
export type AgentStatus = "ok" | "incomplete" | "blocked";
export type TipCategory =
  | "urgent"
  | "credible"
  | "duplicate"
  | "low_quality"
  | "misinformation"
  | "needs_review";

export interface CaseFile {
  child_name?: string;
  age?: number;
  clothing?: string;
  last_seen_location?: string;
  last_seen_at?: string;
  medical_conditions?: string[];
  custody_concerns?: boolean;
  missing_fields?: string[];
}

export interface RiskScore {
  level: RiskLevel;
  score: number;
  recommendation: string;
}

export interface TipClassification {
  category: TipCategory;
  priority: number;
  dedupe_id: string;
  reasons: string[];
}

export interface EvidencePacket {
  case_id: string;
  child: Record<string, unknown>;
  risk: RiskScore | null;
  agent_trace: unknown[];
  recommended_recipients: string[];
}
