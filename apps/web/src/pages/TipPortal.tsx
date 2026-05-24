import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type Case } from "@/lib/api";

export default function TipPortal() {
  const [cases, setCases] = useState<Case[]>([]);

  useEffect(() => {
    api.listCases().then(setCases);
  }, []);

  return (
    <div className="panel max-w-2xl mx-auto">
      <h2 className="text-sm font-semibold text-slate-300">Tip submission portal</h2>
      <p className="mt-1 text-xs text-slate-500">
        Select a case to submit a tip. In production, the public portal would only expose
        de-identified case summaries — not full case files.
      </p>
      <ul className="mt-4 space-y-2">
        {cases.map((c) => (
          <li key={c.id}>
            <Link to={`/cases/${c.id}`} className="block panel-raised hover:border-accent-info/40">
              {String(c.case_file?.child_name ?? "Unknown")} —{" "}
              {String(c.case_file?.last_seen_location ?? "—")}
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
