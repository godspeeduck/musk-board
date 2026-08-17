import { useEffect, useRef } from "react";
import { ColorType, createChart } from "lightweight-charts";
import type { TapeBar } from "../lib/api";

export function PriceChart({ bars }: { bars: TapeBar[] }) {
  const host = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!host.current) return;
    const chart = createChart(host.current, {
      autoSize: true,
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
      timeScale: { borderColor: "rgba(255,255,255,0.06)" },
    });
    const candle = chart.addCandlestickSeries({
      upColor: "#3dd68c",
      downColor: "#f07178",
      borderVisible: false,
      wickUpColor: "#3dd68c",
      wickDownColor: "#f07178",
    });
    const vol = chart.addHistogramSeries({
      priceFormat: { type: "volume" },
      priceScaleId: "vol",
    });
    chart.priceScale("vol").applyOptions({ scaleMargins: { top: 0.8, bottom: 0 } });
    candle.setData(
      bars
        .filter((b) => b.open && b.high && b.low && b.close)
        .map((b) => ({
          time: b.date,
          open: b.open as number,
          high: b.high as number,
          low: b.low as number,
          close: b.close as number,
        })),
    );
    vol.setData(
      bars.map((b, i) => {
        const prev = i > 0 ? bars[i - 1].close : b.close;
        const up = (b.close ?? 0) >= (prev ?? 0);
        return {
          time: b.date,
          value: b.volume ?? 0,
          color: up ? "rgba(61,214,140,0.35)" : "rgba(240,113,120,0.35)",
        };
      }),
    );
    chart.timeScale().fitContent();
    return () => chart.remove();
  }, [bars]);

  return <div ref={host} className="h-[380px] w-full" />;
}

export function LineChart({
  points,
  color = "#7eb6ff",
  baseline,
}: {
  points: { time: string; value: number }[];
  color?: string;
  baseline?: number;
}) {
  const host = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!host.current) return;
    const clean = points
      .filter((p) => p.time && Number.isFinite(p.value))
      .map((p) => ({ time: p.time, value: p.value }));
    if (clean.length < 2) {
      host.current.replaceChildren();
      const empty = document.createElement("div");
      empty.className = "flex h-[140px] items-center justify-center text-[12px] text-mist";
      empty.textContent = "还没有足够的对齐数据";
      host.current.appendChild(empty);
      return () => {
        host.current?.replaceChildren();
      };
    }
    const chart = createChart(host.current, {
      autoSize: true,
      layout: {
        background: { type: ColorType.Solid, color: "transparent" },
        textColor: "#9aa3b2",
        fontFamily: "IBM Plex Mono, ui-monospace, monospace",
      },
      grid: {
        vertLines: { visible: false },
        horzLines: { color: "rgba(255,255,255,0.04)" },
      },
      rightPriceScale: { borderVisible: false },
      timeScale: { borderVisible: false },
    });
    const line = chart.addLineSeries({ color, lineWidth: 2 });
    line.setData(clean);
    if (baseline != null) {
      line.createPriceLine({
        price: baseline,
        color: "rgba(236,232,223,0.35)",
        lineWidth: 1,
        lineStyle: 2,
        axisLabelVisible: true,
        title: "1.0",
      });
    }
    chart.timeScale().fitContent();
    return () => chart.remove();
  }, [points, color, baseline]);
  return <div ref={host} className="h-[140px] w-full" />;
}
