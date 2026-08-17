export function fmtPrice(n: number | null | undefined, digits = 2): string {
  if (n === null || n === undefined || Number.isNaN(n)) return "—";
  return n.toLocaleString("en-US", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}

export function fmtPct(n: number | null | undefined, signed = true): string {
  if (n === null || n === undefined || Number.isNaN(n)) return "—";
  const v = `${n >= 0 && signed ? "+" : ""}${n.toFixed(2)}%`;
  return v;
}

export function fmtDate(iso?: string | null): string {
  if (!iso) return "—";
  return iso.slice(0, 10);
}

export function clsx(...xs: Array<string | false | null | undefined>): string {
  return xs.filter(Boolean).join(" ");
}

export function tone(n: number | null | undefined): string {
  if (n === null || n === undefined) return "text-mist";
  if (n > 0) return "text-up";
  if (n < 0) return "text-down";
  return "text-mist";
}

export function kindClass(kind: string): string {
  if (kind === "fact") return "text-fact border-fact/30 bg-fact/10";
  if (kind === "speculation") return "text-spec border-spec/30 bg-spec/10";
  return "text-narr border-narr/30 bg-narr/10";
}

export function kindLabel(kind: string): string {
  if (kind === "fact") return "事实";
  if (kind === "speculation") return "猜测";
  return "叙事";
}
