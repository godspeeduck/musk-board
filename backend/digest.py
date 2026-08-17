from __future__ import annotations

from datetime import date, datetime
from typing import Any

from config import HORIZON_LABEL, TIER_LABEL, enrich_symbols
from indicators import pricing_regime
from seed_data import BEAR_NOTES, CHECKPOINTS, PROMISES, SCENARIOS


STATUS_LABEL = {
    "sliding": "滑动",
    "partial": "部分兑现",
    "active": "进行中",
    "early": "早期",
    "watch": "待验证",
}

PRICED_LABEL = {
    "yes": "已计入",
    "partial": "部分计入",
    "no": "未计入",
}

THEME_TITLE = {s["id"]: s["title"] for s in SCENARIOS}

THEME_ROLES = {
    "fsd": {"TSLA": "整车 / FSD 软件", "NVDA": "训练算力", "TSM": "推理芯片代工"},
    "optimus": {
        "TSLA": "整机、软件、部分自研关节",
        "NVDA": "训练算力",
        "002050.SZ": "直线执行器总成",
        "601689.SS": "旋转/直线执行器组装",
        "688017.SS": "谐波减速器",
        "6594.T": "精密电机",
    },
    "energy": {
        "TSLA": "Megapack 系统集成",
        "300750.SZ": "LFP 电芯",
        "006400.KS": "储能电芯",
        "373220.KS": "电芯",
        "6752.T": "圆柱电芯",
    },
    "starlink": {"SPCX": "星链运营", "RKLB": "发射对照，非供应商"},
    "starship": {"SPCX": "研制与发射", "RKLB": "发射对照 / 空间板块 Beta"},
    "space_compute": {
        "SPCX": "xAI + 轨道算力叙事",
        "NVDA": "GPU",
        "INTC": "Terafab",
        "CEG": "地面电力",
        "TSLA": "电池 / Terafab 协作",
    },
}


def ledger_payload() -> list[dict[str, Any]]:
    out = []
    for p in PROMISES:
        out.append(
            {
                **p,
                "status_label": STATUS_LABEL.get(p["status"], p["status"]),
                "priced_label": PRICED_LABEL.get(p["priced_in"], p["priced_in"]),
                "theme_title": THEME_TITLE.get(p["theme"], p["theme"]),
                "related_names": enrich_symbols(p.get("related") or [], THEME_ROLES.get(p.get("theme") or "", {})),
            }
        )
    return out


def scenario_payload() -> list[dict[str, Any]]:
    out = []
    for s in SCENARIOS:
        rec = dict(s)
        rec["related_names"] = enrich_symbols(s.get("related") or [], THEME_ROLES.get(s["id"], {}))
        out.append(rec)
    return out


def checkpoints_upcoming(today: date | None = None, n: int = 3) -> list[dict[str, Any]]:
    today = today or date.today()
    items = []
    for c in CHECKPOINTS:
        d = date.fromisoformat(c["date"])
        items.append({**c, "days": (d - today).days})
    items.sort(key=lambda x: x["date"])
    future = [c for c in items if c["days"] >= -2]
    return (future or items)[:n]


def ledger_health() -> dict[str, Any]:
    rows = ledger_payload()
    sliding = [p for p in rows if p["status"] == "sliding"]
    partial = [p for p in rows if p["status"] == "partial"]
    return {
        "sliding": [{"id": p["id"], "title": p["title"], "slip_months": p["slip_months"]} for p in sliding],
        "partial": [{"id": p["id"], "title": p["title"]} for p in partial],
        "watch": [p["title"] for p in rows if p["status"] == "watch"],
    }


def pick_bear(signals: list[dict[str, Any]]) -> str:
    for s in signals:
        if s.get("category") == "监管" and not s.get("is_noise"):
            return f"{s['source']}：{s['title']}"
    health = ledger_health()
    if health["sliding"]:
        top = max(health["sliding"], key=lambda x: x["slip_months"] or 0)
        return f"{top['title']} 已累计滑动约 {top['slip_months']} 个月，乐观时间表仍是主风险。"
    return BEAR_NOTES[0]


def verify_list(signals: list[dict[str, Any]], health: dict[str, Any]) -> list[str]:
    items: list[str] = []
    if health.get("watch"):
        items.append("核对「" + "、".join(health["watch"][:2]) + "」有没有可验证的收入/交付数字。")
    cats = {s.get("category") for s in signals[:8]}
    if "实证" in cats:
        items.append("把今日「实证」条目对上台账：是兑现，还是又一次演示。")
    if "指引" in cats:
        items.append("新指引是否改了日期？改晚了就记一次滑动。")
    if len(items) < 3:
        items.append("TSLA / SPCX 相对纳指是否背离各自的叙事温度。")
    return items[:3]


def weekend_mode(today: date | None = None) -> bool:
    today = today or date.today()
    return today.weekday() >= 5


def build_digest(
    quotes: dict[str, Any],
    signals: list[dict[str, Any]],
    tape_core: dict[str, Any],
    strip: dict[str, Any],
) -> dict[str, Any]:
    rank = {"监管": 0, "实证": 1, "资本": 2, "指引": 3, "组织": 4, "叙事": 5}
    usable = [s for s in signals if not s.get("is_noise")]
    usable.sort(key=lambda s: (rank.get(s.get("category") or "", 9), s.get("published_at") or ""), reverse=False)
    top = usable[:5]
    health = ledger_health()
    regime = pricing_regime(quotes.get("tsla_rs20"), quotes.get("tsla_rsi"), quotes.get("spcx_rs20"))
    tsla = next((i for i in quotes["items"] if i["id"] == "TSLA"), None)
    spcx = next((i for i in quotes["items"] if i["id"] == "SPCX"), None)
    triggered = [
        i
        for i in quotes["items"]
        if i["tier"] not in {"core", "private"}
        and i.get("change_pct") is not None
        and abs(i["change_pct"]) >= 3.5
    ]
    triggered.sort(key=lambda x: abs(x["change_pct"]), reverse=True)

    return {
        "as_of": quotes.get("as_of"),
        "weekend": weekend_mode(),
        "core": {"tsla": tsla, "spcx": spcx, "benchmark": quotes.get("benchmark")},
        "regime": regime,
        "bear": pick_bear(usable),
        "signals": top,
        "noise_count": sum(1 for s in signals if s.get("is_noise")),
        "checkpoints": checkpoints_upcoming(),
        "health": health,
        "triggered": triggered[:4],
        "verify": verify_list(usable, health),
        "tape": {
            "state": tape_core,
            "fund": strip.get("fund"),
            "perp": strip.get("perp"),
        },
        "disclaimer": "框架只摆证据和情景。不构成投资建议，也不给目标价。",
    }


def universe_payload(quotes: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for item in quotes["items"]:
        rec = dict(item)
        rec["tier_label"] = TIER_LABEL.get(item["tier"], item["tier"])
        rec["horizon_label"] = HORIZON_LABEL.get(item.get("horizon") or "", "")
        rec["label"] = f"{item.get('name_zh') or item['id']} {item['id']}"
        out.append(rec)
    return out
