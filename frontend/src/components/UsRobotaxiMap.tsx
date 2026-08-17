import { US_STATE_LABELS, US_STATE_PATHS, US_VIEWBOX } from "../data/usStates";

export type RobotaxiCity = {
  city: string;
  state: string;
  abbr: string;
  lat: number;
  lon: number;
  status: "unsupervised" | "supervised" | "testing" | string;
  launched?: string;
  vehicles?: { count: number; as_of: string; kind: string; source: string } | null;
  note?: string;
};

const RANK: Record<string, number> = { unsupervised: 3, supervised: 2, testing: 1 };
const FILL: Record<string, string> = {
  unsupervised: "rgba(61,214,140,0.55)",
  supervised: "rgba(226,177,92,0.50)",
  testing: "rgba(183,160,255,0.48)",
  idle: "rgba(255,255,255,0.045)",
};
const STROKE: Record<string, string> = {
  unsupervised: "rgba(61,214,140,0.85)",
  supervised: "rgba(226,177,92,0.8)",
  testing: "rgba(183,160,255,0.8)",
  idle: "rgba(236,232,223,0.16)",
};

function stateStatus(cities: RobotaxiCity[]) {
  const out: Record<string, string> = {};
  for (const c of cities) {
    const next = c.status;
    const prev = out[c.abbr];
    if (!prev || (RANK[next] || 0) > (RANK[prev] || 0)) out[c.abbr] = next;
  }
  return out;
}

export function UsRobotaxiMap({ cities }: { cities: RobotaxiCity[] }) {
  const byState = stateStatus(cities);
  return (
    <svg viewBox={US_VIEWBOX} className="h-auto w-full" role="img" aria-label="美国各州 Robotaxi 与 Cybercab 覆盖">
      <rect width="959" height="593" fill="transparent" />
      {Object.entries(US_STATE_PATHS).map(([abbr, d]) => {
        const st = byState[abbr] || "idle";
        return (
          <path
            key={abbr}
            d={d}
            fill={FILL[st] || FILL.idle}
            stroke={STROKE[st] || STROKE.idle}
            strokeWidth={st === "idle" ? 0.8 : 1.2}
          >
            <title>{abbr}</title>
          </path>
        );
      })}
      {Object.entries(byState).map(([abbr]) => {
        const pos = US_STATE_LABELS[abbr];
        if (!pos) return null;
        return (
          <text
            key={`label-${abbr}`}
            x={pos.x}
            y={pos.y}
            textAnchor="middle"
            fill="#ece8df"
            fontSize={abbr === "DC" ? 9 : 11}
            fontFamily="IBM Plex Sans, system-ui, sans-serif"
          >
            {pos.name}
          </text>
        );
      })}
      <g fontSize="12" fill="#9aa3b2">
        <rect x="18" y="548" width="12" height="12" rx="2" fill={FILL.unsupervised} />
        <text x="36" y="558">
          无监督开通
        </text>
        <rect x="138" y="548" width="12" height="12" rx="2" fill={FILL.supervised} />
        <text x="156" y="558">
          有安全员开通
        </text>
        <rect x="268" y="548" width="12" height="12" rx="2" fill={FILL.testing} />
        <text x="286" y="558">
          仅核实到公路测试
        </text>
      </g>
    </svg>
  );
}
