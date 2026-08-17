import { NavLink, useLocation } from "react-router-dom";
import { useEffect, useState } from "react";
import { RefreshCw } from "lucide-react";
import { api } from "../lib/api";

const NAV = [
  { to: "/", label: "今日" },
  { to: "/signals", label: "信号" },
  { to: "/ledger", label: "台账" },
  { to: "/scenarios", label: "情景" },
  { to: "/tape", label: "盘面" },
  { to: "/research", label: "财报" },
  { to: "/ops", label: "运营" },
  { to: "/x", label: "贴文" },
  { to: "/universe", label: "标的" },
];

export function Shell({ children }: { children: React.ReactNode }) {
  const loc = useLocation();
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    setMsg(null);
  }, [loc.pathname]);

  async function refresh() {
    setBusy(true);
    setMsg(null);
    try {
      await api.refresh();
      setMsg("已刷新");
      window.dispatchEvent(new Event("musk-refresh"));
    } catch (err) {
      setMsg(err instanceof Error ? err.message : "刷新失败");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-20 border-b border-white/5 bg-ink-950/80 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center gap-6 px-5 py-3">
          <div className="shrink-0">
            <div className="text-[13px] font-medium tracking-[0.18em] text-paper">马斯克看板</div>
            <div className="text-[11px] text-mist">决策台 · 不给买卖建议</div>
          </div>
          <nav className="flex flex-1 flex-wrap items-center gap-1">
            {NAV.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `rounded-full px-3 py-1 text-[13px] ${
                    isActive ? "bg-paper text-ink-950" : "text-mist hover:bg-white/5 hover:text-paper"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
          <div className="flex items-center gap-3">
            {msg && <span className="text-[11px] text-mist">{msg}</span>}
            <button
              type="button"
              onClick={refresh}
              disabled={busy}
              className="inline-flex items-center gap-1.5 rounded-full border border-white/10 px-3 py-1 text-[12px] text-paper hover:bg-white/5 disabled:opacity-50"
            >
              <RefreshCw size={13} className={busy ? "animate-spin" : ""} />
              刷新简报
            </button>
          </div>
        </div>
        <div className="mx-auto flex max-w-7xl gap-4 px-5 pb-2 text-[11px] text-mist">
          <span className="text-fact">事实 · 交付/财报/监管</span>
          <span className="text-narr">叙事 · 推文/指引/采访</span>
          <span className="text-spec">猜测 · 情景与传导</span>
        </div>
      </header>
      <main className="mx-auto max-w-7xl px-5 py-6">{children}</main>
    </div>
  );
}
