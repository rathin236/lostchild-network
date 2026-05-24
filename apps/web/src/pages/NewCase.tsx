import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "@/lib/api";

const EXAMPLE =
  "A 9 year old child was last seen near King Street at 4:15 PM wearing a red hoodie and black backpack.";

export default function NewCase() {
  const [report, setReport] = useState(EXAMPLE);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const nav = useNavigate();

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const created = await api.createCase(report);
      nav(`/cases/${created.id}`);
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="panel max-w-2xl mx-auto">
      <h2 className="text-sm font-semibold text-slate-300">Report missing child</h2>
      <p className="mt-1 text-xs text-slate-500">
        Free-text report. The Case Intake Agent will extract structured fields.
      </p>
      <textarea
        className="mt-3 w-full h-40 rounded-md border border-white/10 bg-bg-base p-3 text-sm font-mono"
        value={report}
        onChange={(e) => setReport(e.target.value)}
        minLength={10}
        required
      />
      {error && <p className="mt-2 text-xs text-accent-urgent">{error}</p>}
      <div className="mt-3 flex justify-end">
        <button
          type="submit"
          disabled={busy}
          className="rounded-md bg-accent-info px-3 py-1.5 text-sm font-medium hover:bg-accent-info/80 disabled:opacity-50"
        >
          {busy ? "Running agents…" : "Open case"}
        </button>
      </div>
    </form>
  );
}
