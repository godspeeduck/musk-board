import { useEffect, useState } from "react";
import { api, type QuoteItem } from "../lib/api";
import { fmtPct, fmtPrice, tone } from "../lib/format";

const TIER_ORDER = ["core", "spend", "infra", "satellite", "private"];

export function UniversePage() {
  const [items, setItems] = useState<QuoteItem[]>([]);
  const [asOf, setAsOf] = useState("");

  useEffect(() => {
    const load = () =>
      api.universe().then((d) => {
        setItems(d.items);
        setAsOf(d.as_of);
      });
    void load();
    const on = () => void load();
    window.addEventListener("musk-refresh", on);
    return () => window.removeEventListener("musk-refresh", on);
  }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-lg">标的宇宙</h1>
        <p className="text-[13px] text-mist">
          12 只公开股票 + 2 家私人公司。没有明确传导机制的名字不进每日名单。{asOf && ` 行情 ${asOf.replace("T", " ")} UTC`}
        </p>
      </div>
      {TIER_ORDER.map((tier) => {
        const rows = items.filter((i) => i.tier === tier);
        if (!rows.length) return null;
        return (
          <section key={tier}>
            <h2 className="mb-3 text-[13px] uppercase tracking-[0.16em] text-mist">
              {rows[0].tier_label || tier}
            </h2>
            <div className="grid gap-3 md:grid-cols-2">
              {rows.map((r) => (
                <article key={r.id} className="rounded-2xl bg-ink-800 p-4 shadow-panel">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="font-mono text-[13px] text-mist">{r.id}</div>
                      <div className="text-[16px]">{r.name_zh}</div>
                      <div className="text-[12px] text-mist">{r.name}</div>
                      {r.horizon_label && <div className="mt-1 text-[11px] text-narr">{r.horizon_label}</div>}
                    </div>
                    <div className="text-right">
                      <div className="font-mono text-[18px]">{r.kind === "private" ? "—" : fmtPrice(r.price)}</div>
                      <div className={`font-mono text-[13px] ${tone(r.change_pct)}`}>
                        {r.kind === "private" ? "无公开价格" : fmtPct(r.change_pct)}
                      </div>
                    </div>
                  </div>
                  <p className="mt-3 text-[13px] leading-relaxed text-paper/85">{r.transmission}</p>
                  {r.rel_ndx_20d != null && (
                    <div className="mt-2 text-[11px] text-mist">
                      20日相对纳指 {r.rel_ndx_20d.toFixed(3)}
                      {r.rsi14 != null ? ` · RSI ${r.rsi14.toFixed(1)}` : ""}
                    </div>
                  )}
                </article>
              ))}
            </div>
          </section>
        );
      })}
    </div>
  );
}
