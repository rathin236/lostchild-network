const BASE = import.meta.env.VITE_API_BASE ?? "";
const RESPONDER = import.meta.env.VITE_RESPONDER_ID ?? "officer-001";

async function req<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "X-Responder-Id": RESPONDER,
      ...(init.headers ?? {}),
    },
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${body}`);
  }
  return res.json() as Promise<T>;
}

export interface AgentTrace {
  agent: string;
  status: "ok" | "incomplete" | "blocked";
  confidence: number;
  reasons: string[];
  requires_human: boolean;
  stub: boolean;
  payload: Record<string, unknown>;
  timestamp: string;
}

export interface Case {
  id: string;
  created_by: string;
  raw_report: string;
  case_file: Record<string, unknown>;
  trace: AgentTrace[];
  tips?: Tip[];
}

export interface Tip {
  id: string;
  text: string;
  submitter: string;
  classification: AgentTrace;
}

export const api = {
  listCases: () => req<Case[]>("/v1/cases"),
  getCase: (id: string) => req<Case>(`/v1/cases/${id}`),
  createCase: (raw_report: string) =>
    req<Case>("/v1/cases", { method: "POST", body: JSON.stringify({ raw_report }) }),
  submitTip: (caseId: string, text: string) =>
    req<Tip>(`/v1/cases/${caseId}/tips`, {
      method: "POST",
      body: JSON.stringify({ text }),
    }),
};
