import { useEffect, useState } from "react";
import { api, type PromiseRow } from "../lib/api";
import { KindBadge } from "../components/KindBadge";

export function LedgerPage() {
  const [items, setItems] = useState<PromiseRow[]>([]);

  useEffect(() => {
    void api.ledger().then((d) => setItems(d.items));
  }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-lg">承诺台账</h1>
        <p className="text-[13px] text-mist">
          这是看板的核心。滑动不是「粉转黑」，而是对抗乐观时间表的记账。日期会随新指引改写。
        </p>
      </div>
      <div className="overflow-x-auto rounded-2xl bg-ink-800 shadow-panel">
        <table className="w-full min-w-[860px] text-left text-[13px]">
          <thead className="text-[11px] uppercase tracking-[0.12em] text-mist">
            <tr className="border-b border-white/5">
              <th className="px-4 py-3">承诺</th>
              <th className="px-4 py-3">首次</th>
              <th className="px-4 py-3">最新</th>
              <th className="px-4 py-3">状态</th>
              <th className="px-4 py-3">滑点</th>
              <th className="px-4 py-3">市场</th>
              <th className="px-4 py-3">性质</th>
            </tr>
          </thead>
          <tbody>
            {items.map((p) => (
              <tr key={p.id} className="border-b border-white/5 align-top last:border-0">
                <td className="px-4 py-4">
                  <div className="text-paper">{p.title}</div>
                  <div className="mt-1 max-w-md text-[12px] text-mist">{p.latest_quote}</div>
                  <div className="mt-1 text-[11px] text-mist">{p.note}</div>
                  {p.related_names && (
                    <div className="mt-1 text-[11px] text-mist">
                      {p.related_names.map((r) => r.label).join(" · ")}
                    </div>
                  )}
                </td>
                <td className="px-4 py-4 font-mono text-mist">{p.first_stated}</td>
                <td className="px-4 py-4 font-mono text-mist">{p.latest_date}</td>
                <td className="px-4 py-4">
                  <span className={p.status === "sliding" ? "text-slip" : p.status === "partial" ? "text-fact" : "text-narr"}>
                    {p.status_label}
                  </span>
                </td>
                <td className="px-4 py-4 font-mono">{p.slip_months ? `${p.slip_months} 月` : "—"}</td>
                <td className="px-4 py-4 text-mist">{p.priced_label}</td>
                <td className="px-4 py-4">
                  <KindBadge kind={p.kind} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
