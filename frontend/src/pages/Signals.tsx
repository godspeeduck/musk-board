import { useEffect, useMemo, useState } from "react";
import { api, type MediaSource, type Signal } from "../lib/api";
import { CatBadge, KindBadge } from "../components/KindBadge";
import { fmtDate } from "../lib/format";

const CATS = ["全部", "指引", "实证", "资本", "监管", "组织", "叙事", "噪音"];

export function SignalsPage() {
  const [items, setItems] = useState<Signal[]>([]);
  const [media, setMedia] = useState<MediaSource[]>([]);
  const [cat, setCat] = useState("全部");
  const [plat, setPlat] = useState<"all" | "x" | "youtube" | "web">("all");
  const [err, setErr] = useState<string | null>(null);

  async function load() {
    try {
      const data = await api.signals();
      setItems(data.items);
      setMedia(data.media || []);
      setErr(null);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "加载失败");
    }
  }

  useEffect(() => {
    void load();
    const on = () => void load();
    window.addEventListener("musk-refresh", on);
    return () => window.removeEventListener("musk-refresh", on);
  }, []);

  const shown = useMemo(
    () => items.filter((s) => cat === "全部" || s.category === cat),
    [items, cat],
  );
  const mediaShown = useMemo(
    () => media.filter((m) => plat === "all" || m.platform === plat),
    [media, plat],
  );

  return (
    <div className="grid gap-5 lg:grid-cols-12">
      <section className="lg:col-span-8">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-lg">信号流</h1>
            <p className="text-[12px] text-mist">标题给中文对照，原文保留便于核对。账号入口只作手工打开，看板不再自动抓 X。</p>
          </div>
          <div className="flex flex-wrap gap-1">
            {CATS.map((c) => (
              <button
                key={c}
                type="button"
                onClick={() => setCat(c)}
                className={`rounded-full px-2.5 py-1 text-[12px] ${
                  cat === c ? "bg-paper text-ink-950" : "bg-ink-800 text-mist"
                }`}
              >
                {c}
              </button>
            ))}
          </div>
        </div>
        {err && <p className="mb-3 text-[13px] text-down">{err}</p>}
        <ul className="space-y-3">
          {shown.map((s) => (
            <li key={s.id} className="rounded-2xl bg-ink-800 p-4 shadow-panel">
              <div className="mb-2 flex flex-wrap items-center gap-2">
                <KindBadge kind={s.kind} />
                <CatBadge cat={s.category} />
                <span className="text-[11px] text-mist">{s.source}</span>
                <span className="font-mono text-[11px] text-mist">{fmtDate(s.published_at)}</span>
              </div>
              <a href={s.url} target="_blank" rel="noreferrer" className="block text-[15px] leading-snug hover:text-fact">
                {s.title_zh || s.title}
              </a>
              {s.title_zh && s.title_zh !== s.title && (
                <div className="mt-1 text-[12px] text-mist">{s.title}</div>
              )}
              {(s.summary_zh || s.summary) && (
                <p className="mt-2 line-clamp-3 text-[13px] text-mist">{s.summary_zh || s.summary}</p>
              )}
              <div className="mt-2 font-mono text-[11px] text-mist">{s.tickers.join(" · ")}</div>
            </li>
          ))}
          {shown.length === 0 && (
            <li className="rounded-2xl bg-ink-800 p-8 text-center text-mist">这一类暂时是空的。</li>
          )}
        </ul>
      </section>
      <aside className="space-y-4 lg:col-span-4">
        <div className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <h2 className="mb-3 text-[15px]">监控频道</h2>
          <div className="mb-3 flex flex-wrap gap-1">
            {(["all", "x", "youtube", "web"] as const).map((p) => (
              <button
                key={p}
                type="button"
                onClick={() => setPlat(p)}
                className={`rounded-full px-2.5 py-1 text-[11px] ${
                  plat === p ? "bg-paper text-ink-950" : "bg-ink-900 text-mist"
                }`}
              >
                {p === "all" ? "全部" : p === "x" ? "X" : p === "youtube" ? "YouTube" : "网站"}
              </button>
            ))}
          </div>
          <ul className="space-y-3">
            {mediaShown.map((a) => (
              <li key={a.id}>
                <div className="flex items-center justify-between gap-2">
                  <a href={a.url} target="_blank" rel="noreferrer" className="text-[13px] hover:text-fact">
                    {a.name}
                  </a>
                  <span className="text-[11px] text-mist">
                    {tierName(a.tier)} · {platName(a.platform)}
                  </span>
                </div>
                <p className="text-[12px] text-mist">{a.note}</p>
              </li>
            ))}
          </ul>
        </div>
      </aside>
    </div>
  );
}

function tierName(t: string) {
  if (t === "primary") return "一手";
  if (t === "inner") return "内圈";
  if (t === "research") return "研究";
  if (t === "bear") return "空头";
  return t;
}

function platName(p: string) {
  if (p === "youtube") return "YouTube";
  if (p === "web") return "网站";
  return "X";
}
