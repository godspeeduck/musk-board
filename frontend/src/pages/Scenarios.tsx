import { useEffect, useState } from "react";
import { api, type Scenario } from "../lib/api";

export function ScenariosPage() {
  const [items, setItems] = useState<Scenario[]>([]);
  const [weekend, setWeekend] = useState(false);

  useEffect(() => {
    void api.scenarios().then((d) => {
      setItems(d.items);
      setWeekend(d.weekend);
    });
  }, []);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-lg">情景推演</h1>
          <p className="text-[13px] text-mist">
            乐观 = Musk 原话；中性 = 按历史滑点打折；悲观 = 结构延期或叙事被抢走。只写确认/证伪，不写目标价。
          </p>
        </div>
        {weekend && (
          <div className="rounded-full bg-narr/15 px-3 py-1 text-[12px] text-narr">周末复盘模式 · 建议花 20 分钟过完六题</div>
        )}
      </div>
      {weekend && (
        <div className="rounded-2xl border border-white/10 bg-ink-800 p-4 text-[13px] text-mist">
          周末清单：1）台账有没有新滑动 2）哪一档情景更像在被定价 3）相关股的传导是否仍成立 4）写一条空头反证
        </div>
      )}
      <div className="space-y-6">
        {items.map((s) => (
          <article key={s.id} className="rounded-2xl bg-ink-800 p-5 shadow-panel">
            <div className="mb-4">
              <h2 className="text-[16px]">{s.title}</h2>
              <div className="mt-2 flex flex-wrap gap-2">
                {(s.related_names || []).map((r) => (
                  <span key={r.id} className="rounded-full bg-ink-900 px-2 py-1 text-[11px] text-mist">
                    <span className="text-paper">{r.name_zh}</span> {r.id}
                    {r.role ? ` · ${r.role}` : ""}
                  </span>
                ))}
              </div>
            </div>
            <div className="grid gap-3 md:grid-cols-3">
              <Col tone="bull" side={s.bull} />
              <Col tone="base" side={s.base} />
              <Col tone="bear" side={s.bear} />
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}

function Col({
  tone,
  side,
}: {
  tone: "bull" | "base" | "bear";
  side: Scenario["bull"];
}) {
  const border = tone === "bull" ? "border-up/30" : tone === "bear" ? "border-slip/30" : "border-white/10";
  return (
    <div className={`rounded-xl border ${border} bg-ink-900/60 p-4`}>
      <div className="text-[12px] text-paper">{side.label}</div>
      <p className="mt-2 text-[13px] leading-relaxed text-paper/90">{side.thesis}</p>
      <p className="mt-3 text-[12px] text-fact">确认：{side.confirm}</p>
      <p className="mt-1 text-[12px] text-slip">证伪：{side.kill}</p>
    </div>
  );
}
