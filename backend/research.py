from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import yfinance as yf

from config import display_name
from earnings_data import tesla_charts, tesla_yoy_table
from news import signals as load_signals
from translate import translate_zh

EARNINGS = [
    {
        "symbol": "TSLA",
        "period": "2026 Q2",
        "date": "2026-07-22",
        "kind": "fact",
        "metrics": [
            {"label": "营收", "value": "282.4 亿美元", "vs": "同比 +26%，预期约 257 亿", "tone": "up"},
            {"label": "Non-GAAP EPS", "value": "0.33 美元", "vs": "同比 -18%，预期约 0.51", "tone": "down"},
            {"label": "汽车毛利率（不含积分）", "value": "16.3%", "vs": "同比 19.2% → 16.3%", "tone": "down"},
            {"label": "自由现金流", "value": "-10.9 亿美元", "vs": "去年同期 +1.5 亿", "tone": "down"},
            {"label": "储能部署", "value": "13.5 GWh", "vs": "同比约 +40%，环比 +53%", "tone": "up"},
        ],
        "guidance": [
            "全年资本开支将超过 250 亿美元，未来 2–3 年继续上升。",
            "开支指向 Robotaxi、Optimus、半导体、太阳能和 AI 算力。",
            "Cybercab 已在德州超级工厂开始生产。",
            "Semi 仍称按计划。FSD（有监督）渗透率提升。",
        ],
        "takeaway_zh": "卖车和储能把营收做上去了，利润和现金流被资本开支与毛利压缩。电话会是「继续重资本开支换期权」，对短线偏空、对长线叙事中性偏多。",
        "links": [
            {"title": "Q2 2026 股东信 PDF", "url": "https://assets-ir.tesla.com/tesla-contents/IR/TSLA-Q2-2026-Update.pdf"},
            {"title": "Tesla IR 页面", "url": "https://ir.tesla.com/"},
            {"title": "电话会记录（Yahoo）", "url": "https://finance.yahoo.com/quote/TSLA/earnings/TSLA-Q2-2026-earnings_call-653184.html/"},
            {"title": "Electrek 财报稿", "url": "https://electrek.co/2026/07/22/tesla-tsla-q2-2026-financial-results/"},
        ],
    },
    {
        "symbol": "SPCX",
        "period": "2026 Q2（上市后首份）",
        "date": "2026-08-04",
        "kind": "fact",
        "metrics": [
            {"label": "营收", "value": "78.1 亿美元", "vs": "预期约 69.3 亿，超预期", "tone": "up"},
            {"label": "上市价", "value": "IPO 135 美元", "vs": "8 月中旬股价在发行价附近徘徊", "tone": "flat"},
        ],
        "guidance": [
            "市场仍在消化「发射 + Starlink 现金引擎 + xAI 资本开支」三件事能否放在同一张利润表里。",
            "9 月是 Musk「AI 收入超过其他业务」的验证窗，属于叙事，不是已实现指引。",
        ],
        "takeaway_zh": "首份财报营收好于预期，但股价仍在消化 IPO 估值。短线看发射和 AI 收入拆分，长线看 Starlink 自由现金流是否扛得住算力开支。",
        "links": [
            {"title": "CNBC：首份财报后股价回到发行价上方", "url": "https://www.cnbc.com/2026/08/10/spacex-spcx-stock-ipo-price.html"},
            {"title": "SpaceX 官网更新", "url": "https://www.spacex.com/updates"},
        ],
    },
]

SEEDED_TAKES = [
    {
        "symbol": "TSLA",
        "source": "Tesla IR",
        "kind": "fact",
        "title": "Q2 2026 Update（股东信原文）",
        "title_zh": "2026 年二季报股东信",
        "summary_zh": "公司自己把重点放在汽车/能源基本盘、Cybercab 投产和超高资本开支。利润数字弱于叙事。",
        "url": "https://assets-ir.tesla.com/tesla-contents/IR/TSLA-Q2-2026-Update.pdf",
        "date": "2026-07-22",
    },
    {
        "symbol": "TSLA",
        "source": "电话会摘要",
        "kind": "narrative",
        "title": "Capex to exceed $25B as autonomy and Optimus scale",
        "title_zh": "管理层：全年资本开支将超 250 亿美元",
        "summary_zh": "指引的核心不是下季度卖多少车，而是未来两三年继续把现金砸进无人驾驶、机器人和算力。这解释了为什么营收超预期股价仍弱。",
        "url": "https://finance.yahoo.com/quote/TSLA/earnings/TSLA-Q2-2026-earnings_call-653184.html/",
        "date": "2026-07-22",
    },
    {
        "symbol": "SPCX",
        "source": "CNBC",
        "kind": "fact",
        "title": "SpaceX stock closes above $135 IPO price",
        "title_zh": "SpaceX 股价回到发行价上方",
        "summary_zh": "上市后大幅回撤，首份财报营收好于预期后，股价重新站上 135 美元。波动仍是 IPO 后典型的估值消化。",
        "url": "https://www.cnbc.com/2026/08/10/spacex-spcx-stock-ipo-price.html",
        "date": "2026-08-10",
    },
]


def _next_earnings(symbol: str) -> dict[str, Any] | None:
    try:
        cal = yf.Ticker(symbol).calendar
        if isinstance(cal, dict):
            raw = cal.get("Earnings Date") or cal.get("earningsDate")
            if raw:
                return {"raw": str(raw), "source": "Yahoo calendar"}
        if hasattr(cal, "empty") and not cal.empty:
            return {"raw": str(cal.iloc[0, 0]), "source": "Yahoo calendar"}
    except Exception:
        return None
    return None


def _live_quarter(symbol: str) -> list[dict[str, Any]]:
    try:
        stmt = yf.Ticker(symbol).quarterly_income_stmt
        if stmt is None or getattr(stmt, "empty", True):
            return []
        col = stmt.columns[0]
        def pick(*names):
            for n in names:
                if n in stmt.index:
                    val = stmt.loc[n, col]
                    try:
                        return float(val)
                    except Exception:
                        return None
            return None
        rev = pick("Total Revenue", "Operating Revenue")
        ni = pick("Net Income", "Net Income Common Stockholders")
        return [
            {"label": "最近一季营收（Yahoo）", "value": f"{rev/1e8:.1f} 亿美元" if rev else "—", "date": str(col)[:10]},
            {"label": "最近一季净利（Yahoo）", "value": f"{ni/1e8:.1f} 亿美元" if ni else "—", "date": str(col)[:10]},
        ]
    except Exception:
        return []


def _commentary() -> list[dict[str, Any]]:
    items = []
    for s in SEEDED_TAKES:
        items.append(s)
    try:
        news = load_signals(limit=40, include_noise=False)
    except Exception:
        news = []
    keys = ("earn", "guidance", "transcript", "财报", "电话会", "13f", "analyst", "downgrade", "upgrade", "ives", "ark")
    for n in news:
        title = n.get("title") or ""
        blob = title.lower()
        if not any(k in blob or k in title for k in keys):
            continue
        items.append(
            {
                "symbol": (n.get("tickers") or ["TSLA"])[0],
                "source": n.get("source"),
                "kind": n.get("kind") or "narrative",
                "title": title,
                "title_zh": n.get("title_zh") or translate_zh(title),
                "summary_zh": n.get("summary_zh") or translate_zh((n.get("summary") or "")[:280]),
                "url": n.get("url"),
                "date": (n.get("published_at") or "")[:10],
            }
        )
    # de-dup by url/title
    seen = set()
    out = []
    for it in items:
        k = it.get("url") or it.get("title")
        if k in seen:
            continue
        seen.add(k)
        out.append(it)
    return out[:16]


def research_payload() -> dict[str, Any]:
    blocks = []
    for row in EARNINGS:
        rec = dict(row)
        rec["name"] = display_name(row["symbol"])
        rec["live"] = _live_quarter(row["symbol"])
        rec["next"] = _next_earnings(row["symbol"])
        if row["symbol"] == "TSLA":
            rec["yoy_table"] = tesla_yoy_table()
            rec["charts"] = tesla_charts()
            rec["yoy_note"] = "数字来自 Tesla Q2 2026 / Q2 2025 / Q3 2024 Update。同比是同一季度对上年，不是一致预期。"
        else:
            rec["yoy_table"] = []
            rec["charts"] = None
            rec["yoy_note"] = "上市后首份季报，没有可核对的上年同季公开数，所以不做同比表。"
        blocks.append(rec)
    return {
        "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "earnings": blocks,
        "commentary": _commentary(),
        "disclaimer": "数字来自公司文件和公开报道。解读是摘要，不是评级。请点原文核对。",
    }
