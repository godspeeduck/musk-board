import { useEffect, useState } from "react";
import { api, type ChartBlock, type GrokOps, type LaunchRow, type Ops, type WatchSource } from "../lib/api";
import { ChartLegend, TrendChart } from "../components/TrendChart";
import { UsRobotaxiMap } from "../components/UsRobotaxiMap";

export function OpsPage() {
  const [data, setData] = useState<Ops | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    const load = () =>
      api
        .ops()
        .then(setData)
        .catch((e) => setErr(e instanceof Error ? e.message : "加载失败"));
    void load();
    const on = () => void load();
    window.addEventListener("musk-refresh", on);
    return () => window.removeEventListener("musk-refresh", on);
  }, []);

  if (err) return <div className="rounded-2xl bg-ink-800 p-8 text-down">{err}</div>;
  if (!data) return <div className="rounded-2xl bg-ink-800 p-8 text-mist">正在拉取发射库和星链统计…</div>;

  const sl = data.starlink;
  const ln = data.launches;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-lg">运营观察</h1>
        <p className="text-[13px] text-mist">
          同比图把 2024/2025/2026 叠在 1–12 月上。虚线是季节性外推，不是公司指引。
        </p>
      </div>

      {data.grok && <GrokBlock grok={data.grok} />}

      {data.charts && <ChartsBlock charts={data.charts} />}

      <section className="grid gap-4 lg:grid-cols-3">
        <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <div className="flex items-center justify-between">
            <h2 className="text-[15px]">Robotaxi</h2>
            <span className="text-[11px] text-narr">观察 · 未直连</span>
          </div>
          <p className="mt-2 text-[12px] text-mist">{data.robotaxi.note}</p>
          <div className="mt-3 text-[12px] text-paper">{data.robotaxi.official.label}</div>
          <ul className="mt-1 list-disc space-y-1 pl-4 text-[13px]">
            {data.robotaxi.official.points.map((p) => (
              <li key={p}>{p}</li>
            ))}
          </ul>
          <div className="mt-3 flex flex-wrap gap-2">
            <A href={data.robotaxi.tracker_url}>Robotaxi Tracker</A>
            <A href={data.robotaxi.methodology_url}>方法论</A>
            <A href={data.robotaxi.official.url}>Q2 纪要</A>
          </div>
        </article>

        <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <div className="flex items-center justify-between">
            <h2 className="text-[15px]">星链星座</h2>
            <span className={`text-[11px] ${sl.ok ? "text-fact" : "text-slip"}`}>{sl.ok ? "已接入" : "接入失败"}</span>
          </div>
          {sl.ok ? (
            <div className="mt-3 grid grid-cols-2 gap-2 text-[13px]">
              <Stat k="已发射" v={sl.launched} />
              <Stat k="在轨" v={sl.in_orbit} />
              <Stat k="工作星" v={sl.working} />
              <Stat k="工作轨道" v={sl.operational} />
            </div>
          ) : (
            <p className="mt-3 text-[13px] text-slip">{sl.error}</p>
          )}
          <p className="mt-3 text-[12px] text-mist">{sl.note}</p>
          {sl.source_url && <A href={sl.source_url}>{sl.source}</A>}
        </article>

        <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <div className="flex items-center justify-between">
            <h2 className="text-[15px]">发射节奏</h2>
            <span className={`text-[11px] ${ln.ok ? "text-fact" : "text-slip"}`}>{ln.ok ? "已接入" : "接入失败"}</span>
          </div>
          <div className="mt-3 grid grid-cols-2 gap-2 text-[13px]">
            <Stat k="今年已安排/已执行" v={ln.ytd} />
            <Stat k="今年成功" v={ln.ytd_success} />
          </div>
          <p className="mt-3 text-[12px] text-mist">{ln.note || ln.error}</p>
          {ln.source_url && <A href={ln.source_url}>{ln.source}</A>}
        </article>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        {data.tesla_ops && <TeslaOpsCard data={data.tesla_ops} />}
        {data.software && <SoftwareCard data={data.software} />}
        {data.nhtsa && <NhtsaCard data={data.nhtsa} />}
      </section>

      <section className="rounded-2xl bg-ink-800 p-5 shadow-panel">
        <h2 className="text-[15px]">即将发射 · SpaceX</h2>
        <LaunchTable rows={ln.upcoming} empty="暂时没有窗口" />
      </section>

      <section className="grid gap-4 lg:grid-cols-2">
        <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <h2 className="text-[15px]">最近发射</h2>
          <LaunchTable rows={ln.recent} empty="暂无" />
        </article>
        <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <h2 className="text-[15px]">Starship 相关</h2>
          <LaunchTable rows={ln.starship} empty="近期窗口里没有单独标成 Starship 的条目，看 NSF / FAA。" />
        </article>
      </section>

      <section>
        <h2 className="mb-3 text-[15px]">接不到接口的观察清单</h2>
        <div className="grid gap-3 md:grid-cols-2">
          {data.watch.map((w) => (
            <WatchCard key={w.id} title={w.title} ticker={w.ticker} why={w.why} sources={w.sources} lookAt={w.look_at} />
          ))}
        </div>
      </section>

      <section>
        <h2 className="mb-1 text-[15px]">另外值得盯的</h2>
        <p className="mb-3 text-[12px] text-mist">
          你点名的是 Robotaxi、发射准备、Terafab。下面这些同样能验证时间表，而且多数能按周或按季核对。
        </p>
        <div className="grid gap-3 md:grid-cols-2">
          {data.extras.map((w) => (
            <WatchCard key={w.id} title={w.title} ticker={w.ticker} why={w.why} sources={w.sources} />
          ))}
        </div>
      </section>
    </div>
  );
}

function TeslaOpsCard({ data }: { data: Ops["tesla_ops"] }) {
  if (!data) return null;
  return (
    <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
      <div className="flex items-center justify-between">
        <h2 className="text-[15px]">交付 / 储能</h2>
        <span className="text-[11px] text-fact">{data.period} · 官方</span>
      </div>
      <div className="mt-3 grid grid-cols-2 gap-2 text-[13px]">
        <Stat k="交付" v={data.delivered} />
        <Stat k="产量" v={data.produced} />
        <Stat k="储能 GWh" v={data.energy_gwh} digits={1} />
        <Stat k="同比交付" v={null} text={data.yoy_deliveries || "—"} />
      </div>
      <p className="mt-3 text-[12px] text-mist">{data.note}</p>
      <div className="mt-2">
        <A href={data.source_url}>{data.source}</A>
        {data.mirror_url && <A href={data.mirror_url}>Electrek 核对</A>}
      </div>
    </article>
  );
}

function SoftwareCard({ data }: { data: Ops["software"] }) {
  if (!data) return null;
  return (
    <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
      <div className="flex items-center justify-between">
        <h2 className="text-[15px]">软件版本</h2>
        <span className={`text-[11px] ${data.ok ? "text-fact" : "text-slip"}`}>
          {data.ok ? `最新 ${data.latest}` : "接入失败"}
        </span>
      </div>
      <ul className="mt-3 space-y-2 text-[13px]">
        {(data.items || []).map((it) => (
          <li key={it.version}>
            <a href={it.url} target="_blank" rel="noreferrer" className="hover:text-fact">
              {it.version}
              {it.mentions_fsd ? " · 含 FSD/智驾" : ""}
            </a>
            <div className="text-[11px] text-mist">{it.highlights.slice(0, 4).join(" · ")}</div>
          </li>
        ))}
      </ul>
      <p className="mt-3 text-[12px] text-mist">{data.note || data.error}</p>
      {data.source_url && <A href={data.source_url}>Not a Tesla App</A>}
    </article>
  );
}

function NhtsaCard({ data }: { data: Ops["nhtsa"] }) {
  if (!data) return null;
  return (
    <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
      <div className="flex items-center justify-between">
        <h2 className="text-[15px]">NHTSA 召回</h2>
        <span className={`text-[11px] ${data.ok ? "text-fact" : "text-slip"}`}>
          {data.ok ? `${data.count} 条去重` : "接入失败"}
        </span>
      </div>
      <ul className="mt-3 space-y-2 text-[12px]">
        {(data.items || []).slice(0, 5).map((it) => (
          <li key={it.campaign}>
            <a href={it.url} target="_blank" rel="noreferrer" className="hover:text-fact">
              {it.date} · {it.campaign}
              {it.ota ? " · OTA" : ""}
            </a>
            <div className="text-mist">
              {it.component} · {it.summary.slice(0, 90)}
              {it.summary.length > 90 ? "…" : ""}
            </div>
          </li>
        ))}
      </ul>
      <p className="mt-3 text-[12px] text-mist">{data.note || data.error}</p>
      {data.source_url && <A href="https://www.nhtsa.gov/recalls">NHTSA 查询</A>}
    </article>
  );
}

function Stat({ k, v, digits = 0, text }: { k: string; v?: number | null; digits?: number; text?: string }) {
  return (
    <div className="rounded-xl bg-ink-900 p-3">
      <div className="text-[11px] text-mist">{k}</div>
      <div className="font-mono text-[18px]">
        {text ?? (v == null ? "—" : v.toLocaleString(undefined, { maximumFractionDigits: digits }))}
      </div>
    </div>
  );
}

function LaunchTable({ rows, empty }: { rows: LaunchRow[]; empty: string }) {
  if (!rows?.length) return <p className="mt-3 text-[13px] text-mist">{empty}</p>;
  return (
    <ul className="mt-3 space-y-2 text-[13px]">
      {rows.map((r) => (
        <li key={r.name + r.net} className="border-b border-white/5 pb-2 last:border-0">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <a href={r.url} target="_blank" rel="noreferrer" className="hover:text-fact">
              {r.name}
            </a>
            <span className="font-mono text-[11px] text-mist">{(r.net || "").replace("T", " ").slice(0, 16)} UTC</span>
          </div>
          <div className="text-[11px] text-mist">
            {r.status} · {r.rocket} · {r.pad || r.location}
          </div>
        </li>
      ))}
    </ul>
  );
}

function WatchCard({
  title,
  ticker,
  why,
  sources,
  lookAt,
}: {
  title: string;
  ticker: string;
  why: string;
  sources: WatchSource[];
  lookAt?: string[];
}) {
  return (
    <article className="rounded-2xl bg-ink-800 p-4 shadow-panel">
      <div className="flex items-baseline justify-between gap-2">
        <h3 className="text-[14px]">{title}</h3>
        <span className="font-mono text-[11px] text-mist">{ticker}</span>
      </div>
      <p className="mt-1 text-[12px] text-mist">{why}</p>
      {lookAt && lookAt.length > 0 && (
        <div className="mt-2 text-[11px] text-paper/80">看：{lookAt.join(" · ")}</div>
      )}
      <ul className="mt-3 space-y-1 text-[12px]">
        {sources.map((s) => (
          <li key={s.url} className="flex flex-wrap items-baseline gap-2">
            <a href={s.url} target="_blank" rel="noreferrer" className="text-fact hover:text-paper">
              {s.name}
            </a>
            <span className="text-mist">
              {s.kind}
              {s.handle ? ` · ${s.handle}` : ""}
              {s.note ? ` · ${s.note}` : ""}
            </span>
          </li>
        ))}
      </ul>
    </article>
  );
}

function GrokBlock({ grok }: { grok: GrokOps }) {
  const f = grok.flagship;
  return (
    <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-[15px]">{grok.title}</h2>
        <span className="text-[11px] text-fact">
          旗舰 {f.name} · {f.date}
        </span>
      </div>
      <p className="mt-1 text-[12px] text-mist">{grok.note}</p>
      <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {grok.users.map((u) => (
          <div key={u.label} className="rounded-xl bg-ink-900 p-3">
            <div className="text-[11px] text-mist">{u.label}</div>
            <div className="font-mono text-[20px]">{u.value.toLocaleString()}</div>
            <div className="text-[11px] text-mist">
              {u.as_of} · {u.kind === "fact" ? "S-1" : "观察"}
            </div>
          </div>
        ))}
        {grok.money.map((m) => (
          <div key={m.label} className="rounded-xl bg-ink-900 p-3">
            <div className="text-[11px] text-mist">{m.label}</div>
            <div className={`font-mono text-[20px] ${m.kind === "narrative" ? "text-narr" : ""}`}>
              {m.value}
              <span className="ml-1 text-[12px] text-mist">{m.unit}</span>
            </div>
            <div className="text-[11px] text-mist">{m.kind === "fact" ? "S-1" : "算术，不是 ARR"}</div>
          </div>
        ))}
      </div>
      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <div>
          <div className="text-[13px] text-paper">
            {f.name} · {f.focus}
          </div>
          <p className="mt-1 text-[12px] text-mist">
            API {f.api_in} / {f.api_out} {f.api_unit} · {f.api_fast} · {f.context}
          </p>
          <div className="mt-2 flex flex-wrap gap-1.5">
            {f.where.map((w) => (
              <span key={w} className="rounded-full bg-ink-900 px-2 py-0.5 text-[11px] text-mist">
                {w}
              </span>
            ))}
          </div>
          <table className="mt-3 w-full text-left text-[12px]">
            <thead className="text-mist">
              <tr>
                <th className="pb-1 font-normal">评测</th>
                <th className="pb-1 font-normal">4.6</th>
                <th className="pb-1 font-normal">4.5</th>
                <th className="pb-1 font-normal">对照</th>
              </tr>
            </thead>
            <tbody>
              {grok.bench.map((b) => (
                <tr key={b.name} className="border-t border-white/5">
                  <td className="py-1">{b.name}</td>
                  <td className="py-1 font-mono">{b.v46}</td>
                  <td className="py-1 font-mono text-mist">{b.v45}</td>
                  <td className="py-1 text-mist">{b.peer}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div>
          <div className="text-[13px] text-paper">最近产品节奏</div>
          <ul className="mt-2 space-y-1 text-[12px] text-mist">
            {grok.recent.map((r) => (
              <li key={r.date + r.text}>
                <span className="text-paper">{r.date}</span> · {r.text}
              </li>
            ))}
          </ul>
          {grok.next && <p className="mt-2 text-[12px] text-spec">{grok.next.text}</p>}
          <div className="mt-3 text-[12px] text-paper">订阅档</div>
          <ul className="mt-1 space-y-1 text-[12px] text-mist">
            {grok.plans.map((p) => (
              <li key={p.name}>
                {p.name} · {p.price} · {p.note}
              </li>
            ))}
          </ul>
        </div>
      </div>
      <div className="mt-3 flex flex-wrap gap-2">
        <a href={f.url} target="_blank" rel="noreferrer" className="text-[11px] text-fact">
          4.6 官方稿
        </a>
        <a href={grok.news_url} target="_blank" rel="noreferrer" className="text-[11px] text-fact">
          x.ai/news
        </a>
        <a href={grok.s1_url} target="_blank" rel="noreferrer" className="text-[11px] text-fact">
          SpaceX S-1
        </a>
        <a href={grok.docs_url} target="_blank" rel="noreferrer" className="text-[11px] text-fact">
          API 文档
        </a>
      </div>
    </article>
  );
}

function ChartsBlock({ charts }: { charts: NonNullable<Ops["charts"]> }) {
  const map = charts.robotaxi_map;
  const allCities = [...(map.cities || []), ...(map.testing || [])];
  return (
    <div className="space-y-4">
      <section className="grid gap-4 lg:grid-cols-2">
        <ChartCard block={charts.deliveries} />
        {charts.production && <ChartCard block={charts.production} />}
        <ChartCard
          block={charts.fsd}
          extra={
            charts.fsd.latest_attach
              ? `全球付费用户曲线 · 北美新车 attach ${charts.fsd.latest_attach.value}%（仅 ${charts.fsd.latest_attach.period} 披露）`
              : undefined
          }
        />
        <ChartCard block={charts.china_wholesale} />
        <ChartCard block={charts.launches_monthly} />
      </section>
      <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
        <div className="flex items-center justify-between gap-3">
          <h2 className="text-[15px]">{map.title}</h2>
          <span className="text-[11px] text-narr">按州着色 · 城市在图下</span>
        </div>
        <p className="mt-1 text-[12px] text-mist">{map.note}</p>
        <div className="mt-2 text-[12px] text-paper">
          已开通 {map.official_cities} 城 / {map.official_states.join(" · ")} · Cybercab 产能口径{" "}
          {map.cybercab_capacity.value.toLocaleString()} {map.cybercab_capacity.unit}
        </div>
        <div className="mt-3 rounded-xl bg-ink-900 p-2">
          <UsRobotaxiMap cities={allCities} />
        </div>
        <div className="mt-3 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {allCities.map((c) => (
            <div key={`${c.city}-${c.status}-${c.lat}`} className="rounded-xl bg-ink-900 px-3 py-2 text-[12px]">
              <div className="text-paper">
                {c.city} · {c.abbr}
              </div>
              <div className="text-mist">
                {c.status === "testing" ? "公路测试" : c.status === "unsupervised" ? "无监督开通" : "有安全员开通"}
                {c.vehicles?.count != null ? ` · ${c.vehicles.count} 辆` : ""}
                {c.vehicles?.as_of ? ` · ${c.vehicles.as_of}` : ""}
              </div>
            </div>
          ))}
        </div>
        {map.claim_22_77 && (
          <div className="mt-3 rounded-xl border border-slip/30 bg-slip/10 p-3 text-[12px]">
            <div className="text-slip">
              「{map.claim_22_77.claim}」· {map.claim_22_77.verdict}
            </div>
            <p className="mt-1 text-mist">{map.claim_22_77.why}</p>
            <a href={map.claim_22_77.url} target="_blank" rel="noreferrer" className="text-fact">
              {map.claim_22_77.outlet} {map.claim_22_77.date}
            </a>
          </div>
        )}
        <div className="mt-4 grid gap-4 md:grid-cols-2">
          <div>
            <div className="text-[12px] text-paper">量产与测试节点</div>
            <ul className="mt-2 space-y-1 text-[12px] text-mist">
              {(map.production || []).map((p) => (
                <li key={p.date + p.text}>
                  <span className="text-paper">{p.date}</span> · {p.text}
                </li>
              ))}
            </ul>
          </div>
          {map.outlook && (
            <div>
              <div className="text-[12px] text-paper">何时可能转商用（猜测）</div>
              <p className="mt-2 text-[12px] text-mist">{map.outlook.now}</p>
              <p className="mt-1 text-[12px] text-up">{map.outlook.bull}</p>
              <p className="mt-1 text-[12px] text-narr">{map.outlook.base}</p>
              <p className="mt-1 text-[12px] text-slip">{map.outlook.bear}</p>
              {map.outlook.horizon_months && (
                <p className="mt-2 text-[11px] text-mist">
                  距离公开商用大约：乐观 {map.outlook.horizon_months.bull} 个月 · 中性{" "}
                  {map.outlook.horizon_months.base} 个月 · 悲观 {map.outlook.horizon_months.bear} 个月
                </p>
              )}
            </div>
          )}
        </div>
        <a href={map.tracker_url} target="_blank" rel="noreferrer" className="mt-3 inline-block text-[11px] text-fact">
          Robotaxi Tracker
        </a>
      </article>
    </div>
  );
}

function ChartCard({ block, kind = "line", extra }: { block: ChartBlock; kind?: "line" | "bar"; extra?: string }) {
  return (
    <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
      <h2 className="text-[15px]">{block.title}</h2>
      <p className="mt-1 text-[12px] text-mist">{block.note}</p>
      {extra && <p className="mt-1 text-[12px] text-narr">{extra}</p>}
      {block.forecast && (
        <div className="mt-2 rounded-xl bg-ink-900 px-3 py-2 text-[12px]">
          <div className="text-spec">{block.forecast.method}</div>
          <p className="mt-1 text-mist">{block.forecast.why}</p>
        </div>
      )}
      <ChartLegend series={block.series} />
      <TrendChart series={block.series} kind={kind} />
      <div className="mt-1 text-[11px] text-mist">{block.source}</div>
    </article>
  );
}

function A({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <a
      href={href}
      target="_blank"
      rel="noreferrer"
      className="mr-2 inline-block rounded-full bg-ink-900 px-2 py-1 text-[11px] text-fact hover:text-paper"
    >
      {children}
    </a>
  );
}
