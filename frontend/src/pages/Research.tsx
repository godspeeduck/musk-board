import { useEffect, useState } from "react";
import { api, type ChartBlock, type Research } from "../lib/api";
import { KindBadge } from "../components/KindBadge";
import { ChartLegend, TrendChart } from "../components/TrendChart";

export function ResearchPage() {
  const [data, setData] = useState<Research | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    const load = () =>
      api
        .research()
        .then(setData)
        .catch((e) => setErr(e instanceof Error ? e.message : "加载失败"));
    void load();
    const on = () => void load();
    window.addEventListener("musk-refresh", on);
    return () => window.removeEventListener("musk-refresh", on);
  }, []);

  if (err) return <div className="rounded-2xl bg-ink-800 p-8 text-down">{err}</div>;
  if (!data) return <div className="rounded-2xl bg-ink-800 p-8 text-mist">正在汇总财报与研报…</div>;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-lg">财报与研报</h1>
        <p className="text-[13px] text-mist">
          先看最近一季数字和同比，再看电话会指引。中文是摘要，原文链接用来查验。
        </p>
      </div>
      <div className="space-y-4">
        {data.earnings.map((e) => (
          <article key={e.symbol} className="rounded-2xl bg-ink-800 p-5 shadow-panel">
            <div className="flex items-baseline justify-between">
              <h2 className="text-[16px]">{e.name}</h2>
              <span className="text-[12px] text-mist">
                {e.period} · {e.date}
              </span>
            </div>
            <KindBadge kind={e.kind} extra="公司文件 / 公开报道" />
            <ul className="mt-3 grid gap-2 text-[13px] sm:grid-cols-2">
              {e.metrics.map((m) => (
                <li key={m.label} className="flex justify-between gap-3 rounded-xl bg-ink-900 px-3 py-2">
                  <span className="text-mist">{m.label}</span>
                  <span className="text-right">
                    <span className="text-paper">{m.value}</span>
                    <span className="ml-2 text-[11px] text-mist">{m.vs}</span>
                  </span>
                </li>
              ))}
            </ul>
            {e.yoy_table && e.yoy_table.length > 0 && (
              <div className="mt-4 overflow-x-auto">
                <table className="w-full min-w-[640px] text-left text-[12px]">
                  <thead className="text-mist">
                    <tr>
                      <th className="pb-2 font-normal">科目</th>
                      <th className="pb-2 font-normal">Q2 2026</th>
                      <th className="pb-2 font-normal">Q2 2025</th>
                      <th className="pb-2 font-normal">同比</th>
                      <th className="pb-2 font-normal">环比 Q1</th>
                    </tr>
                  </thead>
                  <tbody>
                    {e.yoy_table.map((r) => (
                      <tr key={r.label} className="border-t border-white/5">
                        <td className="py-1.5 text-paper">
                          {r.label}
                          <span className="ml-1 text-mist">{r.unit}</span>
                        </td>
                        <td className="py-1.5 font-mono">{fmtNum(r.current)}</td>
                        <td className="py-1.5 font-mono text-mist">{fmtNum(r.year_ago)}</td>
                        <td className={`py-1.5 font-mono ${tone(r.yoy, r.label)}`}>{fmtPct(r.yoy, r.current, r.year_ago)}</td>
                        <td className={`py-1.5 font-mono ${tone(r.qoq, r.label)}`}>{fmtPct(r.qoq, r.current, r.prev_q)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {e.yoy_note && <p className="mt-2 text-[11px] text-mist">{e.yoy_note}</p>}
              </div>
            )}
            {e.yoy_note && (!e.yoy_table || e.yoy_table.length === 0) && (
              <p className="mt-3 text-[12px] text-mist">{e.yoy_note}</p>
            )}
            {e.charts && (
              <div className="mt-4 grid gap-4 lg:grid-cols-3">
                <MiniChart block={e.charts.revenue} />
                <MiniChart block={e.charts.fcf} />
                <MiniChart block={e.charts.segments} />
              </div>
            )}
            {e.live?.length > 0 && (
              <div className="mt-3 text-[12px] text-mist">
                {e.live.map((l) => (
                  <div key={l.label}>
                    {l.label}：{l.value}
                  </div>
                ))}
              </div>
            )}
            <div className="mt-4">
              <div className="text-[12px] text-narr">电话会 / 管理层指引</div>
              <ul className="mt-1 list-disc space-y-1 pl-4 text-[13px] text-paper/90">
                {e.guidance.map((g) => (
                  <li key={g}>{g}</li>
                ))}
              </ul>
            </div>
            <p className="mt-3 text-[13px] leading-relaxed text-paper">{e.takeaway_zh}</p>
            <div className="mt-3 flex flex-wrap gap-2">
              {e.links.map((l) => (
                <a
                  key={l.url}
                  href={l.url}
                  target="_blank"
                  rel="noreferrer"
                  className="rounded-full bg-ink-900 px-2 py-1 text-[11px] text-fact hover:text-paper"
                >
                  {l.title}
                </a>
              ))}
            </div>
          </article>
        ))}
      </div>

      <section className="rounded-2xl bg-ink-800 p-5 shadow-panel">
        <h2 className="text-[15px]">机构与知名投资者解读</h2>
        <p className="mt-1 text-[12px] text-mist">来自 IR、新闻和预置来源。不是买卖建议。</p>
        <ul className="mt-4 space-y-4">
          {data.commentary.map((c) => (
            <li key={c.url + c.title} className="border-b border-white/5 pb-3 last:border-0">
              <div className="mb-1 flex flex-wrap items-center gap-2">
                <KindBadge kind={c.kind} />
                <span className="text-[11px] text-mist">
                  {c.source} · {c.symbol} · {c.date}
                </span>
              </div>
              <a href={c.url} target="_blank" rel="noreferrer" className="text-[14px] hover:text-fact">
                {c.title_zh || c.title}
              </a>
              {c.title_zh && c.title_zh !== c.title && (
                <div className="mt-1 text-[12px] text-mist">{c.title}</div>
              )}
              {c.summary_zh && <p className="mt-1 text-[13px] text-mist">{c.summary_zh}</p>}
            </li>
          ))}
        </ul>
      </section>
      <p className="text-[11px] text-mist">{data.disclaimer}</p>
    </div>
  );
}

function MiniChart({ block }: { block: ChartBlock }) {
  return (
    <div className="rounded-xl bg-ink-900 p-3">
      <div className="text-[13px] text-paper">{block.title}</div>
      <p className="mt-1 text-[11px] text-mist">{block.note}</p>
      <ChartLegend series={block.series} />
      <TrendChart series={block.series} height={180} />
      <div className="text-[10px] text-mist">{block.source}</div>
    </div>
  );
}

function fmtNum(v: number | null | undefined) {
  if (v == null) return "—";
  return v.toLocaleString(undefined, { maximumFractionDigits: 2 });
}

function fmtPct(v: number | null | undefined, cur?: number | null, prev?: number | null) {
  if (cur != null && prev != null && cur * prev < 0) return cur < 0 ? "转负" : "转正";
  if (v == null) return "—";
  const sign = v > 0 ? "+" : "";
  return `${sign}${(v * 100).toFixed(0)}%`;
}

function tone(v: number | null | undefined, label: string) {
  if (v == null) return "text-mist";
  const invert = label.includes("资本开支");
  const good = invert ? v < 0 : v > 0;
  if (Math.abs(v) < 0.005) return "text-mist";
  return good ? "text-up" : "text-down";
}
