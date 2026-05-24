import type { AgentTrace as Trace } from "@/lib/api";

const STATUS_COLORS: Record<string, string> = {
  ok: "bg-accent-low/15 text-accent-low",
  incomplete: "bg-accent-moderate/15 text-accent-moderate",
  blocked: "bg-accent-urgent/15 text-accent-urgent",
};

export function AgentTrace({ trace }: { trace: Trace[] }) {
  if (!trace.length) {
    return <p className="text-sm text-slate-500">No agent activity yet.</p>;
  }
  return (
    <ol className="space-y-2">
      {trace.map((t, i) => (
        <li key={i} className="panel-raised">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="font-mono text-sm">{t.agent}</span>
              <span className={`pill ${STATUS_COLORS[t.status] ?? ""}`}>{t.status}</span>
              {t.stub && <span className="pill bg-accent-urgent/15 text-accent-urgent">STUB</span>}
              {t.requires_human && (
                <span className="pill bg-accent-info/15 text-accent-info">needs human</span>
              )}
            </div>
            <span className="font-mono text-xs text-slate-500">
              {(t.confidence * 100).toFixed(0)}%
            </span>
          </div>
          {t.reasons.length > 0 && (
            <ul className="mt-2 text-xs text-slate-400 list-disc list-inside">
              {t.reasons.map((r, j) => (
                <li key={j}>{r}</li>
              ))}
            </ul>
          )}
        </li>
      ))}
    </ol>
  );
}
