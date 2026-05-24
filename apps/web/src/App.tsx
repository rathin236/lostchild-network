import { NavLink, Route, Routes } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import NewCase from "./pages/NewCase";
import CaseDetail from "./pages/CaseDetail";
import TipPortal from "./pages/TipPortal";

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-white/5 bg-bg-panel">
        <div className="mx-auto max-w-7xl px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="font-mono text-sm text-accent-info">LCN</span>
            <h1 className="text-sm font-semibold">LostChild Network — Command Center</h1>
            <span className="pill bg-yellow-500/15 text-yellow-300">MVP</span>
          </div>
          <nav className="flex gap-4 text-sm">
            <NavLink to="/" end className={navCls}>Dashboard</NavLink>
            <NavLink to="/cases/new" className={navCls}>New Case</NavLink>
            <NavLink to="/tips" className={navCls}>Tips Portal</NavLink>
          </nav>
        </div>
      </header>
      <main className="flex-1 mx-auto w-full max-w-7xl px-6 py-6">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/cases/new" element={<NewCase />} />
          <Route path="/cases/:id" element={<CaseDetail />} />
          <Route path="/tips" element={<TipPortal />} />
        </Routes>
      </main>
    </div>
  );
}

function navCls({ isActive }: { isActive: boolean }) {
  return isActive ? "text-white" : "text-slate-400 hover:text-white";
}
