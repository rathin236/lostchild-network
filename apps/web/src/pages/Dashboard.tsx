import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type Case } from "@/lib/api";
import { Map } from "@/components/Map";

export default function Dashboard() {
  const [cases, setCases] = useState<Case[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.listCases().then(setCases).catch((e) => setError(String(e)));
  }, []);

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <section className="panel lg:col-span-2">
        <h2 className="mb-3 text-sm font-semibold text-slate-300">Live map</h2>
        <Map />
      </section>
      <section className="panel">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-sm font-semibold text-slate-300">Active cases</h2>
          <Link to="/cases/new" className="text-xs text-accent-info hover:underline">
            New case →
          </Link>
        </div>
        {error && <p className="text-xs text-accent-urgent">{error}</p>}
        {cases.length === 0 ? (
          <p className="text-sm text-slate-500">No cases yet.</p>
        ) : (
          <ul className="space-y-2">
            {cases.map((c) => (
              <li key={c.id}>
                <Link to={`/cases/${c.id}`} className="block panel-raised hover:border-accent-info/40">
                  <div className="font-mono text-xs text-slate-500">{c.id.slice(0, 8)}…</div>
                  <div className="text-sm">{String(c.case_file?.child_name ?? "Unknown")}</div>
                  <div className="text-xs text-slate-400">
                    last seen: {String(c.case_file?.last_seen_location ?? "—")}
                  </div>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
