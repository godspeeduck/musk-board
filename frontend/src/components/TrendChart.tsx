import { useEffect, useRef } from "react";
import { ColorType, LineStyle, createChart } from "lightweight-charts";

export type TrendPoint = { time: string; value: number; label?: string };
export type TrendSeries = { id: string; name: string; color: string; points: TrendPoint[]; dashed?: boolean };

export function TrendChart({
  series,
  height = 220,
  kind = "line",
}: {
  series: TrendSeries[];
  height?: number;
  kind?: "line" | "bar";
}) {
  const host = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!host.current) return;
    const usable = series.filter((s) => s.points.filter((p) => Number.isFinite(p.value)).length >= 2);
    if (!usable.length) {
      host.current.replaceChildren();
      const empty = document.createElement("div");
      empty.className = "flex items-center justify-center text-[12px] text-mist";
      empty.style.height = `${height}px`;
      empty.textContent = "样本不足，暂不画图";
      host.current.appendChild(empty);
      return () => host.current?.replaceChildren();
    }

    const chart = createChart(host.current, {
      autoSize: true,
      height,
      layout: {
        background: { type: ColorType.Solid, color: "transparent" },
        textColor: "#9aa3b2",
        fontFamily: "IBM Plex Mono, ui-monospace, monospace",
      },
      grid: {
        vertLines: { color: "rgba(255,255,255,0.04)" },
        horzLines: { color: "rgba(255,255,255,0.04)" },
      },
      rightPriceScale: { borderColor: "rgba(255,255,255,0.06)" },
      timeScale: { borderColor: "rgba(255,255,255,0.06)", tickMarkFormatter: monthTick },
      localization: { timeFormatter: monthTick },
    });

    usable.forEach((s) => {
      const data = s.points
        .filter((p) => p.time && Number.isFinite(p.value))
        .map((p) => ({ time: p.time, value: p.value }));
      if (kind === "bar" && !s.dashed) {
        const bars = chart.addHistogramSeries({
          color: s.color,
          priceFormat: { type: "volume", precision: 0, minMove: 1 },
          lastValueVisible: false,
          priceLineVisible: false,
        });
        bars.setData(data);
      } else {
        const line = chart.addLineSeries({
          color: s.color,
          lineWidth: 2,
          lineStyle: s.dashed ? LineStyle.Dashed : LineStyle.Solid,
          title: s.name,
          lastValueVisible: false,
          priceLineVisible: false,
          priceFormat: { type: "volume", precision: 0, minMove: 1 },
        });
        line.setData(data);
      }
    });
    chart.timeScale().fitContent();
    return () => chart.remove();
  }, [series, height, kind]);

  return <div ref={host} style={{ height }} className="w-full" />;
}

function monthTick(time: unknown) {
  const raw =
    typeof time === "string"
      ? time
      : time && typeof time === "object" && "year" in (time as object) && "month" in (time as object)
        ? `${(time as { year: number }).year}-${String((time as { month: number }).month).padStart(2, "0")}-01`
        : time && typeof time === "object" && "month" in (time as object)
          ? `2000-${String((time as { month: number }).month).padStart(2, "0")}-01`
          : String(time ?? "");
  const year = Number(raw.slice(0, 4));
  const month = Number(raw.slice(5, 7));
  if (!Number.isFinite(month) || month <= 0) return raw;
  if (Number.isFinite(year) && year !== 2000) return `${String(year).slice(2)}Q${Math.ceil(month / 3)}`;
  return `${month}月`;
}

export function ChartLegend({ series }: { series: TrendSeries[] }) {
  return (
    <div className="mb-2 flex flex-wrap gap-3 text-[11px] text-mist">
      {series.map((s) => (
        <span key={s.id} className="inline-flex items-center gap-1.5">
          <span
            className="inline-block h-1.5 w-4"
            style={{
              background: s.dashed ? "transparent" : s.color,
              borderTop: s.dashed ? `1.5px dashed ${s.color}` : undefined,
              backgroundColor: s.dashed ? "transparent" : s.color,
            }}
          />
          {s.name}
        </span>
      ))}
    </div>
  );
}
