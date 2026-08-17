import { kindClass, kindLabel } from "../lib/format";

export function KindBadge({ kind, extra }: { kind: string; extra?: string }) {
  return (
    <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] ${kindClass(kind)}`}>
      {extra || kindLabel(kind)}
    </span>
  );
}

export function CatBadge({ cat }: { cat: string }) {
  return (
    <span className="inline-flex rounded-full border border-white/10 bg-white/5 px-2 py-0.5 text-[11px] text-paper/80">
      {cat}
    </span>
  );
}
