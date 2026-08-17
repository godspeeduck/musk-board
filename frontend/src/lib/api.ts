export type Kind = "fact" | "narrative" | "speculation";

export type QuoteItem = {
  id: string;
  name: string;
  name_zh: string;
  label?: string;
  tier: string;
  tier_label?: string;
  horizon?: string;
  horizon_label?: string;
  kind: string;
  market: string;
  theme: string[];
  transmission: string;
  price: number | null;
  change_pct: number | null;
  rel_ndx_20d: number | null;
  rsi14: number | null;
  stale?: boolean;
};

export type RelatedName = {
  id: string;
  name_zh: string;
  name: string;
  label: string;
  role: string;
  horizon: string;
};

export type Signal = {
  id: string;
  source: string;
  title: string;
  title_zh?: string;
  summary: string;
  summary_zh?: string;
  url: string;
  published_at: string;
  category: string;
  kind: Kind;
  tickers: string[];
  related_themes: string[];
  is_noise: boolean;
};

export type MediaSource = {
  id: string;
  platform: "x" | "youtube" | "web";
  name: string;
  url: string;
  tier: string;
  note: string;
};

export type PromiseRow = {
  id: string;
  theme: string;
  theme_title: string;
  title: string;
  first_stated: string;
  latest_date: string;
  latest_quote: string;
  status: string;
  status_label: string;
  slip_months: number;
  priced_in: string;
  priced_label: string;
  kind: Kind;
  related: string[];
  related_names?: RelatedName[];
  note: string;
};

export type ScenarioSide = {
  label: string;
  thesis: string;
  confirm: string;
  kill: string;
};

export type Scenario = {
  id: string;
  title: string;
  related: string[];
  related_names?: RelatedName[];
  bull: ScenarioSide;
  base: ScenarioSide;
  bear: ScenarioSide;
};

export type Digest = {
  as_of: string;
  weekend: boolean;
  core: {
    tsla: QuoteItem | null;
    spcx: QuoteItem | null;
    benchmark: { symbol: string; name: string; price: number | null; change_pct: number | null };
  };
  regime: { label: string; code: string; detail: string; caveat: string };
  bear: string;
  signals: Signal[];
  noise_count: number;
  checkpoints: { id: string; date: string; title: string; days: number; related: string[]; kind: Kind; why: string }[];
  health: {
    sliding: { id: string; title: string; slip_months: number }[];
    partial: { id: string; title: string }[];
    watch: string[];
  };
  triggered: QuoteItem[];
  verify: string[];
  tape: {
    state: { label: string; detail: string; code: string };
    fund: { label: string; detail: string };
    perp: { label: string; detail: string; crowded?: boolean | null };
  };
  disclaimer: string;
};

export type TapeBar = {
  date: string;
  open: number | null;
  high: number | null;
  low: number | null;
  close: number | null;
  volume: number | null;
  rsi: number | null;
  rs: number | null;
  ma20: number | null;
  ma50: number | null;
  ma200: number | null;
};

export type Tape = {
  symbol: string;
  name: string;
  price: number | null;
  change_pct: number | null;
  rsi14: number | null;
  rel_ndx_20d: number | null;
  rel_ndx_60d: number | null;
  ma20: number | null;
  ma50: number | null;
  ma200: number | null;
  state: { label: string; detail: string; code: string };
  bars: TapeBar[];
  note: string;
};

export type HolderRow = {
  holder: string;
  label: string;
  shares: number | null;
  pct_out: number | null;
  value: number | null;
  reported: string | null;
  change_pct: number | null;
  action: string;
  note: string;
};

export type PerpVenue = {
  ok: boolean;
  venue: string;
  symbol: string;
  mark?: number | null;
  index?: number | null;
  basis_pct?: number | null;
  funding?: number | null;
  funding_avg_30?: number | null;
  open_interest?: number | null;
  oi_change_1d?: number | null;
  long_account_pct?: number | null;
  taker_buy_sell?: number | null;
  day_notional?: number | null;
  error?: string;
};

export type PerpSymbol = {
  equity: string;
  binance: PerpVenue;
  hyperliquid: PerpVenue;
  crowding: { label: string; code: string; score: number; detail: string; hint: string };
};

export type Flows = {
  ark: {
    ok: boolean;
    as_of: string | null;
    note: string;
    tsla: { weight: number | null; shares: number | null } | null;
    spcx?: { weight: number | null; shares: number | null } | null;
    error?: string;
  };
  holders: {
    tsla: { institutions: HolderRow[]; insiders: Record<string, unknown>[]; majors: { item: string; value: string }[]; lag: string };
    spcx: { institutions: HolderRow[]; insiders: Record<string, unknown>[]; majors: { item: string; value: string }[]; lag: string };
    ark_rows: HolderRow[];
  };
  perps: {
    TSLA: PerpSymbol;
    SPCX: PerpSymbol;
    note: string;
    how_to_read: string[];
  };
  arkk: { price: number | null; change_pct: number | null };
  strip: Digest["tape"];
};

export type LaunchRow = {
  name: string;
  net: string;
  status: string;
  rocket: string;
  pad: string;
  location: string;
  url: string;
};

export type WatchSource = {
  name: string;
  kind: string;
  url: string;
  handle?: string;
  note?: string;
};

export type ChartSeries = {
  id: string;
  name: string;
  color: string;
  dashed?: boolean;
  points: { time: string; value: number; label?: string }[];
};

export type ForecastMeta = {
  method: string;
  why: string;
  base?: Record<string, number>;
  bull?: Record<string, number>;
  bear?: Record<string, number>;
  rejected?: string;
};

export type ChartBlock = {
  title: string;
  kind: string;
  note: string;
  source: string;
  factor?: number | null;
  forecast?: ForecastMeta;
  series: ChartSeries[];
  latest_attach?: { region: string; value: number; period: string };
};

export type RobotaxiCity = {
  city: string;
  state: string;
  abbr: string;
  lat: number;
  lon: number;
  status: string;
  launched?: string;
  vehicles?: { count: number; as_of: string; kind: string; source: string } | null;
  note?: string;
};

export type RobotaxiMap = {
  title: string;
  kind: string;
  note: string;
  official_cities: number;
  official_states: string[];
  cybercab_capacity: { value: number; unit: string; as_of: string; note: string };
  cities: RobotaxiCity[];
  testing?: RobotaxiCity[];
  claim_22_77?: {
    claim: string;
    outlet: string;
    date: string;
    url: string;
    verdict: string;
    why: string;
  };
  production?: { date: string; text: string; kind: string }[];
  outlook?: {
    now: string;
    bull: string;
    base: string;
    bear: string;
    horizon_months?: { bull: number; base: number; bear: number };
  };
  tracker_url: string;
};

export type GrokOps = {
  title: string;
  kind: string;
  as_of: string;
  note: string;
  flagship: {
    name: string;
    date: string;
    kind: string;
    focus: string;
    context: string;
    api_in: number;
    api_out: number;
    api_unit: string;
    api_fast: string;
    where: string[];
    url: string;
  };
  bench: { name: string; v46: number; v45: number; peer: string }[];
  users: { label: string; value: number; unit: string; as_of: string; kind: string; note: string }[];
  money: { label: string; value: number; unit: string; kind: string; note: string }[];
  plans: { name: string; price: string; note: string }[];
  recent: { date: string; text: string; kind: string }[];
  next?: { kind: string; text: string };
  s1_url: string;
  news_url: string;
  docs_url: string;
};

export type Ops = {
  as_of: string;
  grok?: GrokOps;
  charts?: {
    deliveries: ChartBlock;
    production?: ChartBlock;
    fsd: ChartBlock;
    china_wholesale: ChartBlock;
    launches_monthly: ChartBlock;
    robotaxi_map: RobotaxiMap;
  };
  launches: {
    ok: boolean;
    source?: string;
    source_url?: string;
    ytd?: number | null;
    ytd_success?: number | null;
    upcoming: LaunchRow[];
    recent: LaunchRow[];
    starship: LaunchRow[];
    note?: string;
    error?: string;
  };
  starlink: {
    ok: boolean;
    source?: string;
    source_url?: string;
    launched?: number;
    in_orbit?: number;
    working?: number;
    operational?: number;
    ascent?: number;
    down?: number;
    note?: string;
    error?: string;
  };
  tesla_ops?: {
    ok: boolean;
    period: string;
    date: string;
    produced: number;
    delivered: number;
    energy_gwh: number;
    model3y_delivered?: number;
    other_delivered?: number;
    yoy_deliveries?: string;
    note: string;
    source: string;
    source_url: string;
    mirror_url?: string;
    confirmed?: boolean;
  };
  software?: {
    ok: boolean;
    latest?: string;
    source_url?: string;
    note?: string;
    error?: string;
    items: { version: string; url: string; highlights: string[]; mentions_fsd: boolean }[];
  };
  nhtsa?: {
    ok: boolean;
    count: number;
    source_url?: string;
    note?: string;
    error?: string;
    items: {
      campaign: string;
      date: string;
      component: string;
      summary: string;
      ota: boolean;
      units?: number | string | null;
      url: string;
    }[];
  };
  robotaxi: {
    connected: boolean;
    note: string;
    official: { label: string; points: string[]; url: string };
    tracker_url: string;
    methodology_url: string;
    look_at: string[];
  };
  watch: {
    id: string;
    title: string;
    ticker: string;
    connected: boolean;
    why: string;
    look_at: string[];
    sources: WatchSource[];
  }[];
  extras: {
    id: string;
    title: string;
    ticker: string;
    why: string;
    sources: WatchSource[];
  }[];
};

export type MuskXPost = {
  id: string;
  created_at: string;
  kind: string;
  text: string;
  text_zh?: string;
  url: string;
  likes?: number | null;
  views?: number | null;
  replies?: number | null;
  reposts?: number | null;
  quote_handle?: string | null;
  quote_text?: string | null;
  quote_text_zh?: string | null;
  themes: string[];
  mentions: string[];
  relevant: boolean;
  promise: boolean;
};

export type MuskX = {
  as_of: string;
  ok: boolean;
  note: string;
  source: string;
  advice: string[];
  errors?: string[];
  profile: {
    ok: boolean;
    handle?: string;
    name?: string;
    bio?: string;
    followers?: number | null;
    following?: number | null;
    likes?: number | null;
    url?: string;
    source?: string;
    error?: string;
  };
  following_delta?: number | null;
  following_history: { taken_at: string; followers?: number | null; following?: number | null; following_delta?: number | null }[];
  last_follow_change?: { taken_at: string; following?: number | null; following_delta?: number | null } | null;
  posts: MuskXPost[];
  themes: { id: string; label: string; count: number; invest: boolean }[];
  cadence: { date: string; count: number }[];
  mentions: { handle: string; count: number; url: string }[];
  stats: { n: number; relevant: number; promises: number; originals: number; quotes: number; replies: number; acks: number };
  watch: { name: string; url: string; why: string }[];
};

export type Research = {
  as_of: string;
  disclaimer: string;
  earnings: {
    symbol: string;
    name: string;
    period: string;
    date: string;
    kind: Kind;
    metrics: { label: string; value: string; vs: string; tone?: string }[];
    guidance: string[];
    takeaway_zh: string;
    links: { title: string; url: string }[];
    live: { label: string; value: string; date: string }[];
    next: { raw: string; source: string } | null;
    yoy_table?: {
      label: string;
      unit: string;
      current: number | null;
      year_ago: number | null;
      prev_q: number | null;
      yoy: number | null;
      qoq: number | null;
      note?: string | null;
    }[];
    charts?: { revenue: ChartBlock; fcf: ChartBlock; segments: ChartBlock } | null;
    yoy_note?: string;
  }[];
  commentary: {
    symbol: string;
    source: string;
    kind: Kind;
    title: string;
    title_zh: string;
    summary_zh: string;
    url: string;
    date: string;
  }[];
};

async function get<T>(path: string): Promise<T> {
  const res = await fetch(path);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  return res.json() as Promise<T>;
}

export const api = {
  digest: (force = false) => get<Digest>(`/api/digest${force ? "?force=true" : ""}`),
  signals: () =>
    get<{ items: Signal[]; noise_count: number; accounts: { handle: string; name: string; tier: string; note: string }[]; media: MediaSource[] }>(
      "/api/signals",
    ),
  ledger: () => get<{ items: PromiseRow[] }>("/api/ledger"),
  scenarios: () => get<{ weekend: boolean; items: Scenario[] }>("/api/scenarios"),
  universe: () => get<{ as_of: string; items: QuoteItem[] }>("/api/universe"),
  tape: (symbol: string, period = "1y") => get<Tape>(`/api/tape/${symbol}?period=${period}`),
  flows: () => get<Flows>("/api/flows"),
  research: () => get<Research>("/api/research"),
  ops: (force = false) => get<Ops>(`/api/ops${force ? "?force=true" : ""}`),
  muskX: (force = false) => get<MuskX>(`/api/x${force ? "?force=true" : ""}`),
  refresh: () =>
    fetch("/api/refresh", { method: "POST" }).then((r) => {
      if (!r.ok) throw new Error("刷新失败");
      return r.json();
    }),
};
