import { clsx, fmtPct, fmtPrice, tone } from "../lib/format";

export function PriceBlock({
  label,
  price,
  change,
  compact = false,
}: {
  label: string;
  price: number | null | undefined;
  change: number | null | undefined;
  compact?: boolean;
}) {
  return (
    <div>
      <div className="text-[11px] uppercase tracking-[0.16em] text-mist">{label}</div>
      <div className={clsx("font-mono tabular text-paper", compact ? "text-xl" : "text-3xl")}>
        {fmtPrice(price)}
      </div>
      <div className={clsx("font-mono text-sm tabular", tone(change))}>{fmtPct(change)}</div>
    </div>
  );
}
