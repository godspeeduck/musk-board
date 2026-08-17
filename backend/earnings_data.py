"""Tesla IR quarterly financials, $ millions unless noted.

Sources: Tesla Q3 2024 / Q2 2025 / Q2 2026 Update PDFs.
YoY is same-quarter prior year. Not consensus.
"""

from __future__ import annotations

from typing import Any

# month 3/6/9/12 so it overlays on the same 1–12 axis as ops charts.
# Values in USD millions except eps (USD) and margin (percent).
TSLA_Q: dict[str, dict[int, dict[int, float]]] = {
    "revenue": {
        2024: {3: 21301, 6: 25500, 9: 25182, 12: 25707},
        2025: {3: 19335, 6: 22496, 9: 28095, 12: 24901},
        2026: {3: 22387, 6: 28236},
    },
    "auto": {
        2024: {3: 17378, 6: 19878, 9: 20016, 12: 19798},
        2025: {3: 13967, 6: 16661, 9: 21205, 12: 17693},
        2026: {3: 16234, 6: 20516},
    },
    "energy": {
        2024: {3: 1635, 6: 3014, 9: 2376, 12: 3061},
        2025: {3: 2730, 6: 2789, 9: 3415, 12: 3837},
        2026: {3: 2408, 6: 3139},
    },
    "services": {
        2024: {3: 2288, 6: 2608, 9: 2790, 12: 2848},
        2025: {3: 2638, 6: 3046, 9: 3475, 12: 3371},
        2026: {3: 3745, 6: 4581},
    },
    "gross_profit": {
        2024: {3: 3696, 6: 4578, 9: 4997, 12: 4179},
        2025: {3: 3153, 6: 3878, 9: 5054, 12: 5009},
        2026: {3: 4720, 6: 4751},
    },
    "fcf": {
        2024: {3: -2531, 6: 1342, 9: 2742, 12: 2034},
        2025: {3: 664, 6: 146, 9: 3990, 12: 1420},
        2026: {3: 1444, 6: -1092},
    },
    "capex": {
        2024: {3: 2773, 6: 2272, 9: 3513, 12: 2780},
        2025: {3: 1492, 6: 2394, 9: 2248, 12: 2393},
        2026: {3: 2493, 6: 5789},
    },
    "gaap_ni": {
        2024: {3: 1129, 6: 1478, 9: 2167},
        2025: {6: 1170, 9: 1370, 12: 840},
        2026: {3: 480, 6: 1110},
    },
    "op_income": {
        2024: {3: 1171, 6: 1605, 9: 2717},
        2025: {6: 920, 9: 1860, 12: 1570},
        2026: {3: 940, 6: 398},
    },
}

YEAR_COLORS = {2024: "#8b92a1", 2025: "#7eb6ff", 2026: "#3dd68c"}
SEGMENT_COLORS = {"auto": "#7eb6ff", "energy": "#3dd68c", "services": "#e2b15c"}


def _pct(cur: float | None, prev: float | None) -> float | None:
    if cur is None or prev is None or prev == 0:
        return None
    return (cur - prev) / abs(prev)


def _overlay(by_year: dict[int, dict[int, float]]) -> list[dict[str, Any]]:
    series = []
    for year in sorted(by_year):
        pts = [{"time": f"2000-{m:02d}-01", "value": float(v), "label": f"{m}月"} for m, v in sorted(by_year[year].items())]
        if len(pts) < 2:
            continue
        series.append(
            {
                "id": str(year),
                "name": f"{year}",
                "color": YEAR_COLORS.get(year, "#ece8df"),
                "dashed": False,
                "points": pts,
            }
        )
    return series


def _latest_pair(metric: str, year: int = 2026, month: int = 6) -> tuple[float | None, float | None, float | None]:
    cur = TSLA_Q[metric].get(year, {}).get(month)
    yago = TSLA_Q[metric].get(year - 1, {}).get(month)
    prev_q_month = 3 if month == 6 else (12 if month == 3 else month - 3)
    prev_q_year = year if month != 3 else year - 1
    prev = TSLA_Q[metric].get(prev_q_year, {}).get(prev_q_month)
    return cur, yago, prev


def tesla_yoy_table() -> list[dict[str, Any]]:
    rows = [
        ("营收", "revenue", "亿美元", 0.01, 1),
        ("汽车收入", "auto", "亿美元", 0.01, 1),
        ("能源收入", "energy", "亿美元", 0.01, 1),
        ("服务及其他", "services", "亿美元", 0.01, 1),
        ("毛利", "gross_profit", "亿美元", 0.01, 1),
        ("营业利润", "op_income", "亿美元", 0.01, 2),
        ("GAAP 净利", "gaap_ni", "亿美元", 0.01, 2),
        ("自由现金流", "fcf", "亿美元", 0.01, 2),
        ("资本开支", "capex", "亿美元", 0.01, 1),
    ]
    extra = [
        {
            "label": "Non-GAAP EPS",
            "unit": "美元",
            "current": 0.33,
            "year_ago": 0.40,
            "prev_q": None,
            "yoy": (0.33 - 0.40) / 0.40,
            "qoq": None,
            "note": "华尔街预期约 0.51–0.53",
        },
        {
            "label": "汽车毛利率（不含积分）",
            "unit": "%",
            "current": 16.3,
            "year_ago": 19.2,
            "prev_q": None,
            "yoy": (16.3 - 19.2) / 19.2,
            "qoq": None,
            "note": "Q2 电话会：从 19.2% 降到 16.3%",
        },
        {
            "label": "能源毛利率",
            "unit": "%",
            "current": 20.4,
            "year_ago": 39.5,
            "prev_q": None,
            "yoy": (20.4 - 39.5) / 39.5,
            "qoq": None,
            "note": "部署量创新高，单瓦利润下滑",
        },
        {
            "label": "车辆交付",
            "unit": "辆",
            "current": 480126,
            "year_ago": 384122,
            "prev_q": 358023,
            "yoy": (480126 - 384122) / 384122,
            "qoq": (480126 - 358023) / 358023,
            "note": None,
        },
        {
            "label": "储能部署",
            "unit": "GWh",
            "current": 13.5,
            "year_ago": None,
            "prev_q": None,
            "yoy": 0.40,
            "qoq": 0.53,
            "note": "公司口径同比约 +40%，环比 +53%；未公布去年精确 GWh",
        },
    ]
    out = []
    for label, key, unit, scale, digits in rows:
        cur, yago, prev = _latest_pair(key)
        out.append(
            {
                "label": label,
                "unit": unit,
                "current": None if cur is None else round(cur * scale, digits),
                "year_ago": None if yago is None else round(yago * scale, digits),
                "prev_q": None if prev is None else round(prev * scale, digits),
                "yoy": _pct(cur, yago),
                "qoq": _pct(cur, prev),
                "note": None,
            }
        )
    out.extend(extra)
    return out


def tesla_charts() -> dict[str, Any]:
    rev = _overlay(TSLA_Q["revenue"])
    fcf = _overlay(TSLA_Q["fcf"])
    # last 8 quarters of segment revenue as a continuous series (not YoY overlay)
    segs = []
    for key, name in (("auto", "汽车"), ("energy", "能源"), ("services", "服务及其他")):
        pts = []
        for year in (2024, 2025, 2026):
            for m, v in sorted(TSLA_Q[key].get(year, {}).items()):
                # consecutive axis: year*12+m mapped onto 2024-01 etc
                pts.append({"time": f"{year}-{m:02d}-01", "value": v / 100.0, "label": f"{year} Q{m // 3}"})
        segs.append({"id": key, "name": name, "color": SEGMENT_COLORS[key], "dashed": False, "points": pts})
    return {
        "revenue": {
            "title": "营收 · 同比",
            "kind": "fact",
            "note": "Tesla IR 财务摘要，百万美元已换成亿美元画图。横轴 1–12 月，三年重叠。Q2 2026 同比 +26%。",
            "source": "Tesla Q2 2026 / Q2 2025 / Q3 2024 Update",
            "series": rev,
        },
        "fcf": {
            "title": "自由现金流 · 同比",
            "kind": "fact",
            "note": "经营现金流 − 资本开支。Q2 2026 是 2024 年初以来首次转负，主因资本开支同比 +142%。",
            "source": "Tesla IR 财务摘要",
            "series": fcf,
        },
        "segments": {
            "title": "分业务营收",
            "kind": "fact",
            "note": "汽车 / 能源 / 服务及其他，连续季度，单位亿美元。服务同比 +50% 是这季最快的一块。",
            "source": "Tesla IR 财务摘要",
            "series": segs,
        },
    }
