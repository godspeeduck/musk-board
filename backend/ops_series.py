"""Year-over-year overlay series for operations charts.

X axis is calendar month 1–12. Each year is a line.
2026 remaining months are a seasonal forecast (dashed), not official guidance.
"""

from __future__ import annotations

from typing import Any

YEAR_COLORS = {2024: "#8b92a1", 2025: "#7eb6ff", 2026: "#3dd68c"}
FORECAST_COLOR = "#e2b15c"
CURRENT_YEAR = 2026

# Tesla IR. Quarterly values plotted on Mar/Jun/Sep/Dec so years overlay.
DELIVERED_Q: dict[int, dict[int, int]] = {
    2024: {3: 386810, 6: 443956, 9: 462890, 12: 495570},
    2025: {3: 336681, 6: 384122, 9: 497099, 12: 418227},
    2026: {3: 358023, 6: 480126},
}
PRODUCED_Q: dict[int, dict[int, int]] = {
    2024: {3: 433371, 6: 410831, 9: 469796, 12: 459445},
    2025: {3: 362615, 6: 410244, 9: 447450, 12: 434358},
    2026: {3: 408386, 6: 451758},
}

# Global paid FSD users (buyout + subscription). Not North America only.
# Tesla has not published a regional user series. NA attach disclosed once: Q2 2026 >55%.
FSD_Q: dict[int, dict[int, int]] = {
    2025: {3: 850000, 6: 950000, 9: 1040000, 12: 1100000},
    2026: {3: 1280000, 6: 1480000},
}

# SpaceX orbital launches by calendar month. Falcon 9/Heavy from Wikipedia launch
# lists + Starship from List of Starship launches. Year totals match spacexnow
# (2024=138, 2025=170). 2026 only through July — August is incomplete.
# Live Launch Library overlays this when the API is not rate-limited.
SPACEX_LAUNCH_M: dict[int, dict[int, int]] = {
    2024: {1: 10, 2: 9, 3: 13, 4: 12, 5: 13, 6: 12, 7: 6, 8: 12, 9: 9, 10: 12, 11: 17, 12: 13},
    2025: {1: 14, 2: 12, 3: 12, 4: 14, 5: 17, 6: 15, 7: 13, 8: 15, 9: 16, 10: 16, 11: 13, 12: 13},
    2026: {1: 13, 2: 12, 3: 15, 4: 12, 5: 12, 6: 14, 7: 13},
}

# CPCA Giga Shanghai wholesale = China domestic + export. Columns 2024 / 2025 / 2026.
CHINA_M: dict[int, dict[int, int]] = {
    2024: {1: 71447, 2: 60365, 3: 89064, 4: 62167, 5: 72573, 6: 71007, 7: 74117, 8: 86697, 9: 88321, 10: 68280, 11: 78856, 12: 93766},
    2025: {1: 63238, 2: 30688, 3: 78828, 4: 58459, 5: 61662, 6: 71599, 7: 67886, 8: 83192, 9: 90812, 10: 61497, 11: 86700, 12: 97171},
    2026: {1: 69129, 2: 58599, 3: 85670, 4: 79478, 5: 85982, 6: 89091, 7: 93579},
}

# Commercial Robotaxi (paying riders). Status from Tesla / earnings.
ROBOTAXI_LIVE = [
    {"city": "Austin", "state": "Texas", "abbr": "TX", "lat": 30.27, "lon": -97.74, "status": "unsupervised", "launched": "2025-06-22", "vehicles": {"count": 143, "as_of": "2026-08-15", "kind": "observation", "source": "Robotaxi Tracker 抽样"}, "note": "最早商用。"},
    {"city": "Dallas", "state": "Texas", "abbr": "TX", "lat": 32.78, "lon": -96.80, "status": "unsupervised", "launched": "2026-04-18", "vehicles": {"count": 22, "as_of": "2026-08-15", "kind": "observation", "source": "Robotaxi Tracker 抽样"}, "note": ""},
    {"city": "Houston", "state": "Texas", "abbr": "TX", "lat": 29.76, "lon": -95.37, "status": "unsupervised", "launched": "2026-04-18", "vehicles": {"count": 25, "as_of": "2026-08-15", "kind": "observation", "source": "Robotaxi Tracker 抽样"}, "note": ""},
    {"city": "Bay Area", "state": "California", "abbr": "CA", "lat": 37.77, "lon": -122.42, "status": "supervised", "launched": "2025-09-01", "vehicles": None, "note": "官方仍有安全员。"},
    {"city": "Miami", "state": "Florida", "abbr": "FL", "lat": 25.76, "lon": -80.19, "status": "unsupervised", "launched": "2026-07-01", "vehicles": {"count": 1, "as_of": "2026-08-15", "kind": "observation", "source": "Robotaxi Tracker 抽样"}, "note": ""},
    {"city": "Orlando", "state": "Florida", "abbr": "FL", "lat": 28.54, "lon": -81.38, "status": "unsupervised", "launched": "2026-07-01", "vehicles": {"count": 2, "as_of": "2026-08-15", "kind": "observation", "source": "Robotaxi Tracker 抽样"}, "note": ""},
    {"city": "Tampa", "state": "Florida", "abbr": "FL", "lat": 27.95, "lon": -82.46, "status": "unsupervised", "launched": "2026-07-01", "vehicles": {"count": 3, "as_of": "2026-08-15", "kind": "observation", "source": "Robotaxi Tracker 抽样"}, "note": ""},
]

# Cybercab purpose-built test sightings (not paying Robotaxi). Sourced, not the 22/77 claim.
CYBERCAB_TEST = [
    {"city": "Giga Texas / Austin", "state": "Texas", "abbr": "TX", "lat": 30.43, "lon": -97.67, "status": "testing", "vehicles": {"count": 34, "as_of": "2026-05-14", "kind": "observation", "source": "CleanTechnica / Robotaxi Tracker"}, "note": "工厂周边与员工试乘。"},
    {"city": "Bay Area", "state": "California", "abbr": "CA", "lat": 37.34, "lon": -121.89, "status": "testing", "vehicles": {"count": 5, "as_of": "2026-05-14", "kind": "observation", "source": "CleanTechnica"}, "note": "硅谷公路测试。"},
    {"city": "Chicago", "state": "Illinois", "abbr": "IL", "lat": 41.88, "lon": -87.63, "status": "testing", "vehicles": {"count": 2, "as_of": "2026-05-14", "kind": "observation", "source": "CleanTechnica"}, "note": ""},
    {"city": "Boston", "state": "Massachusetts", "abbr": "MA", "lat": 42.36, "lon": -71.06, "status": "testing", "vehicles": {"count": 1, "as_of": "2026-05-14", "kind": "observation", "source": "CleanTechnica"}, "note": ""},
    {"city": "Buffalo", "state": "New York", "abbr": "NY", "lat": 42.89, "lon": -78.88, "status": "testing", "vehicles": {"count": 1, "as_of": "2026-05-14", "kind": "observation", "source": "CleanTechnica"}, "note": ""},
    {"city": "Washington DC", "state": "District of Columbia", "abbr": "DC", "lat": 38.91, "lon": -77.04, "status": "testing", "vehicles": {"count": 1, "as_of": "2026-05-14", "kind": "observation", "source": "CleanTechnica"}, "note": ""},
    {"city": "Wichita", "state": "Kansas", "abbr": "KS", "lat": 37.69, "lon": -97.34, "status": "testing", "vehicles": {"count": 1, "as_of": "2026-05-14", "kind": "observation", "source": "CleanTechnica"}, "note": ""},
    {"city": "Anchorage", "state": "Alaska", "abbr": "AK", "lat": 61.22, "lon": -149.90, "status": "testing", "vehicles": {"count": 1, "as_of": "2026-05-14", "kind": "observation", "source": "CleanTechnica"}, "note": "极寒标定。"},
]

CYBERCAB_CLAIM = {
    "claim": "测试覆盖美国 22 个州、约 77 个城市",
    "outlet": "ABAB News",
    "date": "2026-08-15",
    "url": "https://www.ababnews.com/news/f04cb019-26d8-40a1-b3a7-672c74d6b8d2",
    "verdict": "未核实",
    "why": "ABAB 是加密/财经聚合站，正文只写「Public Information」，没有城市名单，也没有 Tesla IR / Tracker 对照。不能当事实画 77 个点。更扎实的是 CleanTechnica 2026-05-14 对照 Robotaxi Tracker 的点名目击。",
}

CYBERCAB_PRODUCTION = [
    {"date": "2026-02", "text": "德州超级工厂下线首辆量产意图车（公开报道）。", "kind": "fact"},
    {"date": "2026-03", "text": "Giga Texas 目击约 25 辆测试车。", "kind": "observation"},
    {"date": "2026-05", "text": "工厂外约 40 辆列队；奥斯汀目击约 34 辆 Cybercab。", "kind": "observation"},
    {"date": "2026-07", "text": "Q2 电话会：员工在奥斯汀工厂试乘；年产能口径 12.5 万辆。NHTSA/FMVSS 仍在走。", "kind": "fact"},
    {"date": "2026-07", "text": "工厂周边「数百辆」目击；公开商用仍是改装 Model Y。", "kind": "observation"},
]

CYBERCAB_OUTLOOK = {
    "now": "商用 Robotaxi 是 Model Y。Cybercab 仍在公路测试 + 工厂试乘，不能当已规模商用。",
    "bull": "乐观（公司原话）：2026 年底–2027 初量产爬坡，先在已开通 Robotaxi 围栏里替换 Model Y。",
    "base": "中性（按历史滑点）：无方向盘车的 FMVSS 认证拖到 2027 年，公开付费运营最早 2027 下半年，且仍是少数城。",
    "bear": "悲观：认证或安全事件把专用车型推到 2028 以后，Robotaxi 继续靠 Model Y。",
    "horizon_months": {"bull": 6, "base": 12, "bear": 24},
}


def _pts_month(by_month: dict[int, int]) -> list[dict[str, Any]]:
    return [{"time": f"2000-{m:02d}-01", "value": v, "label": f"{m}月"} for m, v in sorted(by_month.items())]


def _actual_overlay(by_year: dict[int, dict[int, int]], last_complete: int) -> list[dict[str, Any]]:
    series: list[dict[str, Any]] = []
    for year in sorted(by_year):
        months = by_year[year]
        if year == CURRENT_YEAR:
            months = {m: v for m, v in months.items() if m <= last_complete}
        if not months:
            continue
        series.append(
            {
                "id": str(year),
                "name": f"{year}",
                "color": YEAR_COLORS.get(year, "#ece8df"),
                "dashed": False,
                "points": _pts_month(months),
            }
        )
    return series


def _fcst_series(
    last_complete: int,
    last_actual: int,
    future: dict[int, int],
    *,
    sid: str,
    name: str,
    color: str,
) -> dict[str, Any]:
    pts = [{"time": f"2000-{last_complete:02d}-01", "value": last_actual, "label": f"{last_complete}月"}]
    for m, v in sorted(future.items()):
        pts.append({"time": f"2000-{m:02d}-01", "value": int(v), "label": f"{m}月预测"})
    return {"id": sid, "name": name, "color": color, "dashed": True, "points": pts}


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _seasonal_from_runrate(
    by_year: dict[int, dict[int, int]],
    last_complete: int,
    lookback: int,
    exclude: set[tuple[int, int]] | None = None,
) -> dict[int, int]:
    """Recent N-month run-rate × 2-year average seasonal index (month / same-year lookback mean)."""
    exclude = exclude or set()
    cur = {m: v for m, v in by_year.get(CURRENT_YEAR, {}).items() if m <= last_complete}
    recent_months = [m for m in range(last_complete - lookback + 1, last_complete + 1) if m in cur]
    run = _mean([cur[m] for m in recent_months])
    if not run:
        return {}
    idx: dict[int, list[float]] = {}
    for year, months in by_year.items():
        if year >= CURRENT_YEAR:
            continue
        base_ms = [m for m in recent_months if m in months and (year, m) not in exclude]
        base = _mean([months[m] for m in base_ms])
        if not base:
            continue
        for m in range(last_complete + 1, 13):
            if m in months and (year, m) not in exclude:
                idx.setdefault(m, []).append(months[m] / base)
    return {m: int(round(run * _mean(vals))) for m, vals in idx.items() if vals}


def _forecast_deliveries() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    last = 6
    series = _actual_overlay(DELIVERED_Q, last)
    # 2025 Q3 was a US tax-credit rush (497k). Do not copy that shape.
    # 2026 Q2 delivered 480k > produced 452k (destocking). H2 closer to factory run-rate.
    # 2024 seasonal vs H1 mean is the cleaner analog: Q3 ~+11%, Q4 ~+19%.
    # Applied to 2026 H1 mean 419k → ~467k / 499k; haircut Q3 for thinner inventory.
    future = {9: 465000, 12: 490000}
    series.append(_fcst_series(last, DELIVERED_Q[2026][6], future, sid="2026-fcst", name="2026 基准", color=FORECAST_COLOR))
    meta = {
        "method": "产能+去库存判断，不用去年同比系数",
        "why": "2025 Q3 有补贴冲量，按同比会画出 57.8 万。基准用 2024 淡旺季套今年上半年均量，Q3 再下调：Q2 已在去库存，H2 更接近约 45 万的产量。Q4 留年终冲量，但没有退坡窗口。",
        "base": future,
        "rejected": "若仍用 1–6 月同比×2025 剩余季：Q3 57.8 万 / Q4 48.6 万",
    }
    return series, meta


def _forecast_production() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    last = 6
    series = _actual_overlay(PRODUCED_Q, last)
    # Factory cadence, not demand seasonality. 2026 Q2 452k after Q1 408k.
    # 2025 H2 was 447k / 434k. No announced H2 shutdown. Flat around Q2 run-rate.
    future = {9: 455000, 12: 450000}
    series.append(_fcst_series(last, PRODUCED_Q[2026][6], future, sid="2026-fcst", name="2026 基准", color=FORECAST_COLOR))
    meta = {
        "method": "工厂节奏，而不是把去年产量再乘一遍",
        "why": "产量看产线。Q2 已回到 45 万，没有宣布 H2 停线，所以按 Q2 附近走平（45.5 / 45.0 万）。套 2024 旺季会到 50 万以上，和近两年 H2 不符。",
        "base": future,
    }
    return series, meta


def _forecast_fsd() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    last = 6
    series = _actual_overlay(FSD_Q, last)
    # Sequential net adds, not YoY. 2025 H2 slowed (+90k / +60k). 2026 re-accelerated (+180k / +200k).
    # NA attach already 55% — remaining pool shrinks. China/EU Supervised just opened — new pool.
    base = {9: 1650000, 12: 1810000}  # +170k, +160k
    bull = {9: 1700000, 12: 1920000}  # +220k, +220k
    bear = {9: 1580000, 12: 1660000}  # +100k, +80k
    last_actual = FSD_Q[2026][6]
    series.append(_fcst_series(last, last_actual, bear, sid="2026-bear", name="2026 保守", color="#8b92a1"))
    series.append(_fcst_series(last, last_actual, base, sid="2026-fcst", name="2026 基准", color=FORECAST_COLOR))
    series.append(_fcst_series(last, last_actual, bull, sid="2026-bull", name="2026 乐观", color="#f0c987"))
    meta = {
        "method": "净增量判断，不用去年同比",
        "why": "按季度净增，不按去年同比。2025 H2 在减速（+9/+6 万），2026 H1 重新加速（+18/+20 万）。北美 attach 已超 55%，中/欧刚开 Supervised。基准从峰值略回落：Q3 +17 万、Q4 +16 万。乐观每季 +22 万，保守 +10/+8 万。",
        "base": base,
        "bull": bull,
        "bear": bear,
    }
    return series, meta


def _forecast_china() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    last = 7
    series = _actual_overlay(CHINA_M, last)
    future = _seasonal_from_runrate(CHINA_M, last, lookback=3)
    series.append(_fcst_series(last, CHINA_M[2026][7], future, sid="2026-fcst", name="2026 基准", color=FORECAST_COLOR))
    meta = {
        "method": "近三月产量 × 两年旺淡季指数",
        "why": "近三月均量已经高于过去两年，再乘去年同比会忽略基数抬高。基准用 5–7 月均量 × 2024/2025 的月度旺淡季指数：8–9 和 11–12 上翘，10 月回落。",
        "base": future,
    }
    return series, meta


def _forecast_launches(by_year: dict[int, dict[int, int]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    last = 7
    series = _actual_overlay(by_year, last)
    # 2024 July (6) was a mishap lull — exclude from seasonal. Blend 2025 shape with flat recent run-rate.
    recent = _mean([by_year.get(2026, {}).get(m, 0) for m in (5, 6, 7)])
    shape_2025 = by_year.get(2025, {})
    mj_2025 = _mean([shape_2025.get(m, 0) for m in (5, 6, 7)]) or 1
    future = {}
    for m in range(8, 13):
        seasonal = (shape_2025.get(m, recent) / mj_2025) if mj_2025 else 1
        future[m] = int(round(0.35 * recent + 0.65 * recent * seasonal))
    series.append(_fcst_series(last, by_year[2026][7], future, sid="2026-fcst", name="2026 基准", color=FORECAST_COLOR))
    meta = {
        "method": "近三月发射节奏 × 工位上限，不完全跟去年",
        "why": "受工位和回收船限制。今年前七个月略慢于 2025，近三月约 13 次。基准把「维持 13 次」和 2025 秋冬形状揉在一起：8 月 13，9–10 月 14，11–12 月 12。",
        "base": future,
    }
    return series, meta


def _merge_launches(launch_by_year: dict[int, dict[int, int]] | None) -> dict[int, dict[int, int]]:
    launches = {year: dict(months) for year, months in SPACEX_LAUNCH_M.items()}
    for year, months in (launch_by_year or {}).items():
        year_i = int(year)
        cleaned = {int(m): int(v) for m, v in months.items()}
        if not cleaned:
            continue
        if year_i < CURRENT_YEAR and len(cleaned) >= 12:
            launches[year_i] = cleaned
        elif year_i == CURRENT_YEAR and sum(1 for m in cleaned if m <= 7) >= 6:
            launches[year_i] = cleaned
    return launches


def charts_payload(launch_by_year: dict[int, dict[int, int]] | None = None) -> dict[str, Any]:
    deliv_s, deliv_m = _forecast_deliveries()
    prod_s, prod_m = _forecast_production()
    china_s, china_m = _forecast_china()
    fsd_s, fsd_m = _forecast_fsd()
    launch_s, launch_m = _forecast_launches(_merge_launches(launch_by_year))

    return {
        "deliveries": {
            "title": "全球交付 · 同比",
            "kind": "fact",
            "note": "官方季度交付，画在 3/6/9/12 月。虚线是判断，不是公司指引。",
            "source": "Tesla IR 季度交付稿",
            "forecast": deliv_m,
            "series": deliv_s,
        },
        "production": {
            "title": "全球产量 · 同比",
            "kind": "fact",
            "note": "官方季度产量。虚线按工厂节奏，不是把去年再乘一遍。",
            "source": "Tesla 股东信",
            "forecast": prod_m,
            "series": prod_s,
        },
        "fsd": {
            "title": "FSD 付费用户 · 同比",
            "kind": "fact",
            "note": "全球买断+订阅。Tesla 没有分地区用户序列。虚线按净增量分基准/乐观/保守，不是去年同比。",
            "source": "Tesla 股东信 / 电话会",
            "latest_attach": {"region": "北美新车", "value": 55.0, "period": "2026 Q2"},
            "forecast": fsd_m,
            "series": fsd_s,
        },
        "china_wholesale": {
            "title": "上海批发 · 同比",
            "kind": "fact",
            "note": "乘联会：上海工厂批发 = 中国内销 + 出口。不是中国零售。",
            "source": "乘联会 / CnEVPost",
            "forecast": china_m,
            "series": china_s,
        },
        "launches_monthly": {
            "title": "SpaceX 月发射 · 同比",
            "kind": "fact",
            "note": "已执行发射按自然月。优先 Launch Library；限流时回退维基百科 Falcon + Starship（年合计已与 spacexnow 核对：2024=138、2025=170）。",
            "source": "Launch Library 2 / 维基百科发射列表",
            "forecast": launch_m,
            "series": launch_s,
        },
        "robotaxi_map": {
            "title": "Robotaxi 开通 / Cybercab 测试",
            "kind": "narrative",
            "note": "一州一种颜色：绿=已无监督开通，黄=有安全员开通，紫=仅核实到 Cybercab 公路测试。城市名单在图下。「22 州 77 城」未采用。",
            "official_cities": 7,
            "official_states": ["TX", "CA", "FL"],
            "cybercab_capacity": {
                "value": 125000,
                "unit": "辆/年产能口径",
                "as_of": "2026 Q2",
                "note": "工厂产能，不是上路车辆。",
            },
            "cities": ROBOTAXI_LIVE,
            "testing": CYBERCAB_TEST,
            "claim_22_77": CYBERCAB_CLAIM,
            "production": CYBERCAB_PRODUCTION,
            "outlook": CYBERCAB_OUTLOOK,
            "tracker_url": "https://robotaxitracker.com/",
        },
    }


def grok_payload() -> dict[str, Any]:
    """Grok / xAI ops. Official filings first; ARR is derived, not company guidance."""
    return {
        "title": "Grok / xAI",
        "kind": "fact",
        "as_of": "2026-08-18",
        "note": "旗舰模型和 API 价来自 x.ai 官方博客。用户和收入来自 SpaceX S-1（截至 2026-03-31）。没有公司公布的 ARR，下面的年化是 Q1×4 的算术，不是指引。",
        "flagship": {
            "name": "Grok 4.6",
            "date": "2026-08-12",
            "kind": "fact",
            "focus": "长程 agent、代码库、交互/视觉项目。官方说是 4.5 的加训，不是从零训的新基座。",
            "context": "约 50 万 token 上下文（第三方整理；4.6 博客未单列窗口）。",
            "api_in": 2,
            "api_out": 6,
            "api_unit": "美元 / 百万 token",
            "api_fast": "快版价格 ×2",
            "where": ["Grok Build", "Cursor", "xAI API", "OpenRouter", "Vercel", "Cloudflare", "GitHub Copilot"],
            "url": "https://x.ai/news/grok-4-6",
        },
        "bench": [
            {"name": "AA Intelligence", "v46": 61, "v45": 56, "peer": "追平 GPT-5.6 Sol（61），略低于 Fable 5 Max（62）"},
            {"name": "GDPVal-AA v2", "v46": 1753, "v45": 1526, "peer": "略高于 GPT-5.6 Sol Max 1728"},
            {"name": "CursorBench v3.2", "v46": 69.9, "v45": 66.7, "peer": "Fable 5 Max 70.5%"},
            {"name": "APEX-Agents", "v46": 57.5, "v45": 47.1, "peer": "GPT-5.6 Sol Max 56.7%"},
        ],
        "users": [
            {
                "label": "用过 Grok 功能的月活",
                "value": 117_000_000,
                "unit": "人",
                "as_of": "2026-03-31",
                "kind": "fact",
                "note": "SpaceX S-1：Grok AI features MAU。含 X 里点过 Grok 的人，不是付费订阅数。",
            },
            {
                "label": "付费用高阶模型",
                "value": 1_900_000,
                "unit": "人",
                "as_of": "2026-03-31",
                "kind": "fact",
                "note": "S-1 口径，Morningstar 转述。付费率大约 1.6%。",
            },
            {
                "label": "X 付费用户里能用到部分 Grok",
                "value": 4_400_000,
                "unit": "人",
                "as_of": "2026-03-31",
                "kind": "fact",
                "note": "Premium / Premium+ 捆绑，不是 SuperGrok。",
            },
        ],
        "money": [
            {
                "label": "xAI Q1 2026 营收",
                "value": 8.18,
                "unit": "亿美元",
                "kind": "fact",
                "note": "占 SpaceX 当季营收约 17%。",
            },
            {
                "label": "xAI Q1 营业亏损",
                "value": 24.7,
                "unit": "亿美元",
                "kind": "fact",
                "note": "烧钱仍远大于收入。",
            },
            {
                "label": "算术年化（Q1×4）",
                "value": 32.7,
                "unit": "亿美元",
                "kind": "narrative",
                "note": "不是公司公布的 ARR。第三方此前常引彭博「独立盘约 5 亿美元 ARR」，和 S-1 单季 8.18 亿对不上，以 S-1 为准。",
            },
        ],
        "plans": [
            {"name": "免费 / X 内", "price": "有限额", "note": "grok.com 与 X 可免费用，额度紧。"},
            {"name": "SuperGrok", "price": "约 $30 / 月", "note": "新模型、更高限额。"},
            {"name": "SuperGrok Heavy", "price": "约 $300 / 月", "note": "多 agent / 最高限额。"},
        ],
        "recent": [
            {"date": "2026-08-14", "text": "Grok 4.6 进入 GitHub Copilot。", "kind": "fact"},
            {"date": "2026-08-12", "text": "发布 Grok 4.6。", "kind": "fact"},
            {"date": "2026-08-11", "text": "推出 Grok Bot。", "kind": "fact"},
            {"date": "2026-08-07", "text": "Imagine Image 2.0。", "kind": "fact"},
            {"date": "2026-07-31", "text": "Imagine Video 1.5 支持参考图。", "kind": "fact"},
            {"date": "2026-07-28", "text": "Build Mode 进入 SuperGrok Heavy 早期测试。", "kind": "fact"},
            {"date": "2026-07-20", "text": "Grok 4.5 上到 grok.com / X / iOS / Android。", "kind": "fact"},
        ],
        "next": {
            "kind": "narrative",
            "text": "管理层对外说 Grok 4.7 很快。当作节奏信号，不是排期。",
        },
        "s1_url": "https://www.sec.gov/Archives/edgar/data/1181412/000162828026036936/spaceexplorationtechnologi.htm",
        "news_url": "https://x.ai/news",
        "docs_url": "https://docs.x.ai",
    }
