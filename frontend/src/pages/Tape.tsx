import { useEffect, useMemo, useState } from "react";
import { api, type Flows, type HolderRow, type PerpSymbol, type Tape } from "../lib/api";
import { PriceChart, LineChart } from "../components/PriceChart";
import { fmtPct, fmtPrice, tone } from "../lib/format";

export function TapePage() {
  const [symbol, setSymbol] = useState<"TSLA" | "SPCX">("TSLA");
  const [tape, setTape] = useState<Tape | null>(null);
  const [flows, setFlows] = useState<Flows | null>(null);
  const [err, setErr] = useState<string | null>(null);

  async function load(sym = symbol) {
    try {
      setErr(null);
      const [t, f] = await Promise.all([api.tape(sym), api.flows()]);
      setTape(t);
      setFlows(f);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "加载失败");
    }
  }

  useEffect(() => {
    void load(symbol);
    const on = () => void load(symbol);
    window.addEventListener("musk-refresh", on);
    return () => window.removeEventListener("musk-refresh", on);
  }, [symbol]);

  const rsiPoints = useMemo(
    () => (tape?.bars || []).filter((b) => b.rsi != null).map((b) => ({ time: b.date, value: b.rsi as number })),
    [tape],
  );
  const rsPoints = useMemo(
    () => (tape?.bars || []).filter((b) => b.rs != null).map((b) => ({ time: b.date, value: b.rs as number })),
    [tape],
  );

  const holderBlock = symbol === "TSLA" ? flows?.holders.tsla : flows?.holders.spcx;
  const perp = symbol === "TSLA" ? flows?.perps.TSLA : flows?.perps.SPCX;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-lg">盘面</h1>
          <p className="text-[13px] text-mist">
            只对特斯拉 / 太空探索做深读。量价服务短线，资金服务中线，永续看当天杠杆拥挤。
          </p>
        </div>
        <div className="flex gap-1">
          {(["TSLA", "SPCX"] as const).map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => setSymbol(s)}
              className={`rounded-full px-3 py-1 text-[13px] ${
                symbol === s ? "bg-paper text-ink-950" : "bg-ink-800 text-mist"
              }`}
            >
              {s === "TSLA" ? "特斯拉 TSLA" : "太空探索 SPCX"}
            </button>
          ))}
        </div>
      </div>

      {err && <div className="rounded-2xl bg-ink-800 p-4 text-down">{err}</div>}

      {tape && (
        <>
          <section className="grid gap-4 md:grid-cols-12">
            <div className="rounded-2xl bg-ink-800 p-5 shadow-panel md:col-span-8">
              <div className="mb-3 flex items-end justify-between">
                <div>
                  <div className="text-[12px] text-mist">{tape.name}</div>
                  <div className="font-mono text-2xl">{fmtPrice(tape.price)}</div>
                </div>
                <div className={`font-mono ${tone(tape.change_pct)}`}>{fmtPct(tape.change_pct)}</div>
              </div>
              <PriceChart bars={tape.bars} />
            </div>
            <div className="space-y-3 md:col-span-4">
              <Box label="量价状态" value={tape.state.label} detail={tape.state.detail} />
              <Box label="RSI(14)" value={fmtPrice(tape.rsi14, 1)} detail="温度计，不单独当扳机" />
              <Box
                label="20日相对纳指"
                value={tape.rel_ndx_20d ? tape.rel_ndx_20d.toFixed(3) : "—"}
                detail={`60日 ${tape.rel_ndx_60d ? tape.rel_ndx_60d.toFixed(3) : "—"} · 大于 1 为相对强`}
              />
              <Box
                label="均线"
                value={`20 ${fmtPrice(tape.ma20, 1)}`}
                detail={`50 ${fmtPrice(tape.ma50, 1)} · 200 ${fmtPrice(tape.ma200, 1)}`}
              />
            </div>
          </section>

          <section className="grid gap-4 md:grid-cols-2">
            <div className="rounded-2xl bg-ink-800 p-5 shadow-panel">
              <h2 className="mb-2 text-[14px]">RSI</h2>
              <LineChart points={rsiPoints} color="#e2b15c" />
            </div>
            <div className="rounded-2xl bg-ink-800 p-5 shadow-panel">
              <h2 className="mb-2 text-[14px]">相对纳指强度</h2>
              <p className="mb-2 text-[11px] text-mist">股价相对纳指的累积强弱，1.0 为同步。向上 = 跑赢大盘。</p>
              <LineChart points={rsPoints} color="#7eb6ff" baseline={1} />
            </div>
          </section>
        </>
      )}

      {flows && (
        <>
          <section className="rounded-2xl bg-ink-800 p-5 shadow-panel">
            <h2 className="text-[15px]">资金与重要股东</h2>
            <p className="mt-1 text-[12px] text-mist">
              {holderBlock?.lag || "13F 滞后约 45 天。ARK 日更。马斯克看 Form 4。"}
            </p>
            <div className="mt-3 flex flex-wrap gap-3 text-[12px] text-mist">
              <span>ARKK {fmtPrice(flows.arkk?.price)} {fmtPct(flows.arkk?.change_pct)}</span>
              <span>ARK 特斯拉 {(flows.ark.tsla?.weight ?? 0).toFixed(2)}%</span>
              <span>ARK 太空探索 {(flows.ark.spcx?.weight ?? 0).toFixed(2)}%</span>
            </div>
            {holderBlock?.majors?.length ? (
              <div className="mt-3 flex flex-wrap gap-2 text-[12px]">
                {holderBlock.majors.map((m) => (
                  <span key={m.item} className="rounded-full bg-ink-900 px-2 py-1 text-mist">
                    {m.item} {m.value}
                  </span>
                ))}
              </div>
            ) : null}
            <HoldersTable
              rows={[...(flows.holders.ark_rows || []).filter((r) => symbol === "TSLA" || r.note.includes("SPCX")), ...(holderBlock?.institutions || [])]}
            />
            {(holderBlock?.insiders || []).length > 0 && (
              <div className="mt-4">
                <h3 className="text-[13px] text-paper">内部人近期成交</h3>
                <ul className="mt-2 space-y-1 text-[12px] text-mist">
                  {holderBlock!.insiders.slice(0, 6).map((row, i) => (
                    <li key={i}>
                      {String(row.date || "")} · {String(row.insider || "")} · {String(row.text || row.position || "")}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </section>

          <section className="rounded-2xl bg-ink-800 p-5 shadow-panel">
            <h2 className="text-[15px]">永续与杠杆拥挤</h2>
            <p className="mt-1 text-[12px] text-mist">{flows.perps.note}</p>
            {perp && <PerpBlock data={perp} />}
            <div className="mt-4 rounded-xl bg-ink-900 p-3 text-[12px] text-mist">
              <div className="mb-1 text-paper">怎么读拥挤度</div>
              <ul className="list-disc space-y-1 pl-4">
                {(flows.perps.how_to_read || []).map((x) => (
                  <li key={x}>{x}</li>
                ))}
              </ul>
            </div>
          </section>
        </>
      )}
    </div>
  );
}

function Box({ label, value, detail }: { label: string; value: string; detail: string }) {
  return (
    <div className="rounded-2xl bg-ink-800 p-4 shadow-panel">
      <div className="text-[11px] text-mist">{label}</div>
      <div className="mt-1 text-[16px] text-paper">{value}</div>
      <div className="mt-1 text-[12px] text-mist">{detail}</div>
    </div>
  );
}

function HoldersTable({ rows }: { rows: HolderRow[] }) {
  if (!rows.length) {
    return <p className="mt-4 text-[13px] text-mist">机构持仓还没拉到。点右上角刷新，或等 Yahoo/13F 源恢复。</p>;
  }
  return (
    <div className="mt-4 overflow-x-auto">
      <table className="w-full min-w-[720px] text-left text-[12px]">
        <thead className="text-[11px] uppercase tracking-[0.12em] text-mist">
          <tr className="border-b border-white/5">
            <th className="py-2 pr-3">持有人</th>
            <th className="py-2 pr-3">动作</th>
            <th className="py-2 pr-3">股数</th>
            <th className="py-2 pr-3">占比</th>
            <th className="py-2 pr-3">相对上期</th>
            <th className="py-2">怎么读</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.label + r.reported} className="border-b border-white/5 align-top">
              <td className="py-2 pr-3">
                <div className="text-paper">{r.label}</div>
                <div className="text-[11px] text-mist">{r.reported || ""}</div>
              </td>
              <td className="py-2 pr-3">{r.action}</td>
              <td className="py-2 pr-3 font-mono">{r.shares != null ? Math.round(r.shares).toLocaleString() : "—"}</td>
              <td className="py-2 pr-3 font-mono">{r.pct_out != null ? `${r.pct_out.toFixed(2)}%` : "—"}</td>
              <td className={`py-2 pr-3 font-mono ${tone(r.change_pct)}`}>{fmtPct(r.change_pct)}</td>
              <td className="py-2 text-mist">{r.note}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function PerpBlock({ data }: { data: PerpSymbol }) {
  const c = data.crowding;
  return (
    <div className="mt-4 space-y-3">
      <div className="rounded-xl border border-white/10 bg-ink-900 p-4">
        <div className="text-[12px] text-mist">综合拥挤度</div>
        <div className="text-[18px] text-paper">{c.label}</div>
        <div className="mt-1 text-[12px] text-mist">{c.detail}</div>
        <div className="mt-2 text-[13px] text-paper/90">{c.hint}</div>
      </div>
      <div className="grid gap-3 md:grid-cols-2">
        <VenueCard title="币安" v={data.binance} />
        <VenueCard title="Hyperliquid" v={data.hyperliquid} />
      </div>
    </div>
  );
}

function VenueCard({ title, v }: { title: string; v: PerpSymbol["binance"] }) {
  if (!v?.ok) {
    return (
      <div className="rounded-xl bg-ink-900 p-3">
        <div className="text-[13px]">{title}</div>
        <div className="mt-2 text-[12px] text-mist">{v?.error || "未上市或接口不可用"}</div>
      </div>
    );
  }
  return (
    <div className="rounded-xl bg-ink-900 p-3 text-[12px]">
      <div className="mb-2 text-[13px] text-paper">
        {title} · {v.symbol}
      </div>
      <div className="grid grid-cols-2 gap-y-1 font-mono">
        <span className="text-mist">标记</span>
        <span>{fmtPrice(v.mark ?? null)}</span>
        <span className="text-mist">费率</span>
        <span className={tone(v.funding ?? null)}>{v.funding == null ? "—" : `${v.funding.toFixed(4)}%`}</span>
        <span className="text-mist">基差</span>
        <span className={tone(v.basis_pct ?? null)}>{fmtPct(v.basis_pct ?? null)}</span>
        <span className="text-mist">持仓量</span>
        <span>{v.open_interest == null ? "—" : v.open_interest.toLocaleString()}</span>
        <span className="text-mist">OI 日变化</span>
        <span className={tone(v.oi_change_1d ?? null)}>{fmtPct(v.oi_change_1d ?? null)}</span>
        <span className="text-mist">多头账户</span>
        <span>{v.long_account_pct == null ? "—" : `${v.long_account_pct.toFixed(1)}%`}</span>
        <span className="text-mist">主动买卖比</span>
        <span>{v.taker_buy_sell == null ? "—" : v.taker_buy_sell.toFixed(2)}</span>
      </div>
    </div>
  );
}
