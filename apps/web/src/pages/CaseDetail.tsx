import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api, type Case } from "@/lib/api";
import { AgentTrace } from "@/components/AgentTrace";
import { Map } from "@/components/Map";

const RISK_COLORS: Record<string, string> = {
  low: "bg-accent-low/15 text-accent-low",
  moderate: "bg-accent-moderate/15 text-accent-moderate",
  high: "bg-accent-high/15 text-accent-high",
  critical: "bg-accent-urgent/15 text-accent-urgent",
};

export default function CaseDetail() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<Case | null>(null);
  const [tip, setTip] = useState("");
  const [busy, setBusy] = useState(false);

  async function reload() {
    if (!id) return;
    const c = await api.getCase(id);
    setData(c);
  }

  useEffect(() => {
    reload();
  }, [id]);

  async function submitTip(e: React.FormEvent) {
    e.preventDefault();
    if (!id || !tip.trim()) return;
    setBusy(true);
    try {
      await api.submitTip(id, tip);
      setTip("");
      await reload();
    } finally {
      setBusy(false);
    }
  }

  if (!data) return <p className="text-sm text-slate-500">Loading…</p>;

  const cf = data.case_file as Record<string, unknown>;
  const risk = data.trace.find((t) => t.agent === "risk_assessment");
  const riskLevel = (risk?.payload?.level as string) ?? "unknown";
  const escalation = data.trace.find((t) => t.agent === "human_escalation");

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <section className="panel lg:col-span-2 space-y-4">
        <div className="flex items-start justify-between">
          <div>
            <div className="font-mono text-xs text-slate-500">{data.id}</div>
            <h2 className="text-lg font-semibold">{String(cf.child_name ?? "Unknown")}</h2>
            <p className="text-sm text-slate-400">
              age {String(cf.age ?? "?")} · last seen {String(cf.last_seen_location ?? "?")}
            </p>
          </div>
          <span className={`pill ${RISK_COLORS[riskLevel] ?? ""}`}>risk: {riskLevel}</span>
        </div>
        <Map />
        <div>
          <h3 className="mb-2 text-sm font-semibold text-slate-300">Agent trace</h3>
          <AgentTrace trace={data.trace} />
        </div>
      </section>

      <section className="space-y-6">
        {escalation && (
          <div className="panel">
            <h3 className="text-sm font-semibold text-slate-300">Approval queue</h3>
            <p className="mt-1 text-xs text-slate-500">
              Recommended recipients:{" "}
              {(escalation.payload?.recommended_recipients as string[] | undefined)?.join(", ") ?? "—"}
            </p>
            <button
              className="mt-3 w-full rounded-md bg-accent-low px-3 py-1.5 text-sm font-medium text-bg-base hover:bg-accent-low/80"
              onClick={() => alert("MVP: approval logged locally only.")}
            >
              Approve escalation
            </button>
          </div>
        )}
        <div className="panel">
          <h3 className="text-sm font-semibold text-slate-300">Submit a tip</h3>
          <form onSubmit={submitTip} className="mt-2 space-y-2">
            <textarea
              className="w-full h-24 rounded-md border border-white/10 bg-bg-base p-2 text-sm"
              value={tip}
              onChange={(e) => setTip(e.target.value)}
              placeholder="Describe what you saw, where, and when."
            />
            <button
              type="submit"
              disabled={busy}
              className="rounded-md bg-accent-info px-3 py-1.5 text-sm font-medium hover:bg-accent-info/80 disabled:opacity-50"
            >
              {busy ? "Triaging…" : "Submit tip"}
            </button>
          </form>
          {data.tips && data.tips.length > 0 && (
            <ul className="mt-3 space-y-2">
              {data.tips.map((t) => (
                <li key={t.id} className="panel-raised text-xs">
                  <div className="mb-1 flex items-center gap-2">
                    <span className="pill bg-bg-base text-slate-300">
                      {String(t.classification.payload?.category ?? "—")}
                    </span>
                    <span className="font-mono text-slate-500">
                      {(t.classification.confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                  <p className="text-slate-300">{t.text}</p>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>
    </div>
  );
}
