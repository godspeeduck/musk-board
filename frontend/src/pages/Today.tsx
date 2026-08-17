import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type Digest, type MuskX, type Ops } from "../lib/api";
import { KindBadge } from "../components/KindBadge";
import { PriceBlock } from "../components/Price";
import { fmtPct, tone } from "../lib/format";

export function TodayPage() {
  const [data, setData] = useState<Digest | null>(null);
  const [ops, setOps] = useState<Ops | null>(null);
  const [xfeed, setXfeed] = useState<MuskX | null>(null);
  const [err, setErr] = useState<string | null>(null);

  async function load(force = false) {
    try {
      setErr(null);
      const [d, o, x] = await Promise.all([
        api.digest(force),
        api.ops(force).catch(() => null),
        api.muskX(force).catch(() => null),
      ]);
      setData(d);
      setOps(o);
      setXfeed(x);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "加载失败");
    }
  }

  useEffect(() => {
    void load();
    const on = () => void load(true);
    window.addEventListener("musk-refresh", on);
    return () => window.removeEventListener("musk-refresh", on);
  }, []);

  if (err) return <Empty text={err} />;
  if (!data) return <Empty text="正在汇总今日简报…" />;

  const { tsla, spcx, benchmark } = data.core;

  return (
    <div className="space-y-5">
      <section className="grid gap-4 md:grid-cols-12">
        <div className="rounded-2xl bg-ink-800 p-5 shadow-panel md:col-span-7">
          <div className="mb-4 flex items-end justify-between">
            <div>
              <h1 className="text-lg text-paper">今日五分钟</h1>
              <p className="text-[12px] text-mist">数据截至 {data.as_of?.replace("T", " ")} UTC</p>
            </div>
            <div className="text-right text-[12px] text-mist">{benchmark?.name} {fmtPct(benchmark?.change_pct)}</div>
          </div>
          <div className="grid grid-cols-2 gap-6">
            <PriceBlock label="TSLA" price={tsla?.price} change={tsla?.change_pct} />
            <PriceBlock label="SPCX" price={spcx?.price} change={spcx?.change_pct} />
          </div>
          <div className="mt-5 grid grid-cols-3 gap-3 text-[12px]">
            <Stat k="量价" v={data.tape.state.label} d={data.tape.state.detail} />
            <Stat k="资金" v={data.tape.fund.label} d={data.tape.fund.detail} />
            <Stat k="合约" v={data.tape.perp.label} d={data.tape.perp.detail} />
          </div>
        </div>

        <div className="space-y-4 md:col-span-5">
          <div className="rounded-2xl bg-ink-800 p-5 shadow-panel">
            <div className="text-[11px] uppercase tracking-[0.16em] text-mist">当前更像在定价</div>
            <div className="mt-1 text-2xl text-paper">{data.regime.label}</div>
            <p className="mt-2 text-[13px] leading-relaxed text-mist">{data.regime.detail}</p>
            <p className="mt-2 text-[11px] text-spec">{data.regime.caveat}</p>
          </div>
          <div className="rounded-2xl border border-slip/30 bg-slip/10 p-5">
            <div className="text-[11px] uppercase tracking-[0.16em] text-slip">空头要点</div>
            <p className="mt-2 text-[14px] leading-relaxed text-paper">{data.bear}</p>
          </div>
        </div>
      </section>

      {ops && (
        <section className="grid gap-3 md:grid-cols-3">
          <div className="rounded-2xl bg-ink-800 p-4 shadow-panel">
            <div className="text-[11px] text-mist">下次 SpaceX 窗口</div>
            <div className="mt-1 text-[13px]">
              {ops.launches.upcoming[0]?.name || "—"}
            </div>
            <div className="font-mono text-[11px] text-mist">
              {(ops.launches.upcoming[0]?.net || "").replace("T", " ").slice(0, 16)} {ops.launches.upcoming[0]?.status || ""}
            </div>
          </div>
          <div className="rounded-2xl bg-ink-800 p-4 shadow-panel">
            <div className="text-[11px] text-mist">今年发射成功</div>
            <div className="font-mono text-[20px]">{ops.launches.ytd_success ?? "—"}</div>
            <div className="text-[11px] text-mist">安排/执行 {ops.launches.ytd ?? "—"}</div>
          </div>
          <div className="rounded-2xl bg-ink-800 p-4 shadow-panel">
            <div className="text-[11px] text-mist">星链工作星</div>
            <div className="font-mono text-[20px]">{ops.starlink.working?.toLocaleString() ?? "—"}</div>
            <div className="text-[11px] text-mist">在轨 {ops.starlink.in_orbit?.toLocaleString() ?? "—"}</div>
          </div>
          <div className="rounded-2xl bg-ink-800 p-4 shadow-panel">
            <div className="text-[11px] text-mist">上季交付 / 储能</div>
            <div className="font-mono text-[20px]">{ops.tesla_ops?.delivered?.toLocaleString() ?? "—"}</div>
            <div className="text-[11px] text-mist">
              {ops.tesla_ops?.period} · 储能 {ops.tesla_ops?.energy_gwh ?? "—"} GWh
            </div>
          </div>
          <div className="rounded-2xl bg-ink-800 p-4 shadow-panel">
            <div className="text-[11px] text-mist">软件 / 召回</div>
            <div className="text-[15px]">{ops.software?.latest ?? "—"}</div>
            <div className="text-[11px] text-mist">NHTSA 召回 {ops.nhtsa?.count ?? "—"} 条</div>
          </div>
          {ops.grok && (
            <div className="rounded-2xl bg-ink-800 p-4 shadow-panel">
              <div className="text-[11px] text-mist">Grok 旗舰</div>
              <div className="text-[15px]">{ops.grok.flagship.name}</div>
              <div className="text-[11px] text-mist">
                月活 {(ops.grok.users[0]?.value ?? 0).toLocaleString()} · Q1 营收 {ops.grok.money[0]?.value} 亿
              </div>
            </div>
          )}
        </section>
      )}

      {xfeed && xfeed.posts.length > 0 && (
        <section className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-[15px]">他刚在 X 上说</h2>
            <Link to="/x" className="text-[12px] text-mist hover:text-paper">
              贴文页
            </Link>
          </div>
          <ul className="space-y-2 text-[13px]">
            {xfeed.posts
              .filter((p) => p.relevant)
              .slice(0, 3)
              .map((p) => (
                <li key={p.id} className="border-b border-white/5 pb-2 last:border-0">
                  <a href={p.url} target="_blank" rel="noreferrer" className="hover:text-fact">
                    {p.text_zh || p.text}
                  </a>
                  <div className="mt-0.5 text-[11px] text-mist">
                    {p.created_at.replace("T", " ").slice(5, 16)} · {(p.themes || []).join(" / ") || p.kind}
                  </div>
                </li>
              ))}
          </ul>
        </section>
      )}

      <section className="grid gap-4 lg:grid-cols-12">
        <div className="rounded-2xl bg-ink-800 p-5 shadow-panel lg:col-span-7">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-[15px]">今日信号</h2>
            <Link to="/signals" className="text-[12px] text-mist hover:text-paper">
              噪音已折叠 {data.noise_count} 条
            </Link>
          </div>
          {data.signals.length === 0 ? (
            <p className="text-[13px] text-mist">还没有抓到相关新闻。点右上角「刷新简报」拉取源。</p>
          ) : (
            <ul className="space-y-3">
              {data.signals.map((s) => (
                <li key={s.id} className="border-b border-white/5 pb-3 last:border-0">
                  <div className="mb-1 flex flex-wrap items-center gap-2">
                    <KindBadge kind={s.kind} extra={s.category} />
                    <span className="text-[11px] text-mist">{s.source}</span>
                    <span className="font-mono text-[11px] text-mist">{s.tickers.join(" ")}</span>
                  </div>
                  <a href={s.url} target="_blank" rel="noreferrer" className="text-[14px] hover:text-fact">
                    {s.title_zh || s.title}
                  </a>
                  {s.title_zh && s.title_zh !== s.title && (
                    <div className="mt-1 text-[11px] text-mist">{s.title}</div>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="space-y-4 lg:col-span-5">
          <div className="rounded-2xl bg-ink-800 p-5 shadow-panel">
            <h2 className="mb-3 text-[15px]">未来检查点</h2>
            <ul className="space-y-3">
              {data.checkpoints.map((c) => (
                <li key={c.id} className="flex gap-3">
                  <div className="w-16 shrink-0 font-mono text-[12px] text-mist">{c.date.slice(5)}</div>
                  <div>
                    <div className="text-[13px]">{c.title}</div>
                    <div className="text-[11px] text-mist">
                      {c.days >= 0 ? `${c.days} 天后` : `已过 ${-c.days} 天`} · {c.related.join(" ")}
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          </div>
          <div className="rounded-2xl bg-ink-800 p-5 shadow-panel">
            <h2 className="mb-3 text-[15px]">承诺健康</h2>
            <div className="flex flex-wrap gap-2">
              {data.health.sliding.map((p) => (
                <span key={p.id} className="rounded-full bg-slip/15 px-2 py-1 text-[12px] text-slip">
                  {p.title} · 滑动 {p.slip_months} 月
                </span>
              ))}
              {data.health.partial.map((p) => (
                <span key={p.id} className="rounded-full bg-fact/10 px-2 py-1 text-[12px] text-fact">
                  {p.title} · 部分兑现
                </span>
              ))}
              {data.health.watch.map((t) => (
                <span key={t} className="rounded-full bg-narr/10 px-2 py-1 text-[12px] text-narr">
                  {t} · 待验证
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        <div className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <h2 className="mb-3 text-[15px]">二阶触发</h2>
          {data.triggered.length === 0 ? (
            <p className="text-[13px] text-mist">今日没有相关股出现足够大的价格偏离，保持折叠。</p>
          ) : (
            <ul className="space-y-2">
              {data.triggered.map((t) => (
                <li key={t.id} className="flex items-center justify-between text-[13px]">
                  <span>
                    {t.name_zh} <span className="text-mist">{t.id}</span>
                  </span>
                  <span className={`font-mono ${tone(t.change_pct)}`}>{fmtPct(t.change_pct)}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <div className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <h2 className="mb-3 text-[15px]">今日该验证</h2>
          <ol className="space-y-2 text-[13px] text-paper/90">
            {data.verify.map((v, i) => (
              <li key={i} className="flex gap-2">
                <span className="text-mist">{i + 1}.</span>
                <span>{v}</span>
              </li>
            ))}
          </ol>
          <p className="mt-4 text-[11px] text-mist">{data.disclaimer}</p>
        </div>
      </section>
    </div>
  );
}

function Stat({ k, v, d }: { k: string; v: string; d: string }) {
  return (
    <div className="rounded-xl bg-ink-900/80 p-3">
      <div className="text-[11px] text-mist">{k}</div>
      <div className="mt-1 text-[14px] text-paper">{v}</div>
      <div className="mt-1 line-clamp-2 text-[11px] text-mist">{d}</div>
    </div>
  );
}

function Empty({ text }: { text: string }) {
  return <div className="rounded-2xl bg-ink-800 p-10 text-center text-mist">{text}</div>;
}
