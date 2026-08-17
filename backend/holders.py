from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pandas as pd
import yfinance as yf

from config import HOLDERS_TTL_SEC
from db import flow_get, flow_set
from flows import fetch_ark, _age_sec, _num


def _as_pct(v: Any) -> float | None:
    n = _num(v)
    if n is None:
        return None
    if abs(n) <= 1.5:
        return n * 100
    return n

HOLDER_NOTE = [
    ("vanguard", "先锋", "最大被动持有人之一。增减多半是指数调仓，不代表主动看多看空。"),
    ("blackrock", "贝莱德", "被动巨头。仓位变化优先看成份股权重，而不是观点。"),
    ("state street", "道富", "被动巨头，逻辑同先锋/贝莱德。"),
    ("ark", "ARK", "主动叙事仓。加减仓比 13F 更及时，适合对照主线叙事。"),
    ("capital group", "资本集团", "主动长线。变动比被动更有信息量。"),
    ("capital research", "资本集团", "主动长线。变动比被动更有信息量。"),
    ("fidelity", "富达", "主动+指数混合。要看是哪只基金在动。"),
    ("musk", "马斯克", "控制权、薪酬和质押比增减股数更重要。看 Form 4，不看 13F。"),
    ("geode", "Geode", "多为指数执行盘，信息量低。"),
    ("norges", "挪威主权", "超长线配置，季度变动通常不大。"),
    ("nvidia", "英伟达", "战略/财务投资。出现在 SPCX 名册上是关联方信号。"),
    ("alphabet", "Alphabet", "谷歌系。出现在 SPCX 名册上更像战略持股，不是日常交易盘。"),
    ("fmr", "富达", "主动+指数混合。看是哪只基金在动。"),
    ("gigafund", "Gigafund", "SpaceX 老股东。变动反映锁定期/减持节奏。"),
]


def _cell(v: Any) -> Any:
    if v is None:
        return None
    if isinstance(v, pd.Timestamp):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, float) and pd.isna(v):
        return None
    if hasattr(v, "item"):
        try:
            return v.item()
        except Exception:
            pass
    return v if isinstance(v, (str, int, float)) else str(v)


def _records(df: Any) -> list[dict[str, Any]]:
    if df is None or not hasattr(df, "empty") or df.empty:
        return []
    out = []
    for _, row in df.reset_index(drop=True).iterrows():
        item = {str(k): _cell(v) for k, v in row.items()}
        out.append(item)
    return out


def _explain(name: str) -> str:
    low = (name or "").lower()
    for key, _zh, note in HOLDER_NOTE:
        if key in low:
            return note
    if "etf" in low or "index" in low:
        return "指数/ETF 通道，变动多半是被动再平衡。"
    return "对照上期股数：增加=加仓，减少=减仓。13F 滞后约 45 天。"


def _label(name: str) -> str:
    low = (name or "").lower()
    for key, zh, _note in HOLDER_NOTE:
        if key in low:
            return f"{zh} · {name}"
    return name


def _delta(curr: list[dict[str, Any]], prev: list[dict[str, Any]]) -> list[dict[str, Any]]:
    prev_map = {}
    for row in prev:
        name = str(row.get("Holder") or row.get("holder") or "")
        prev_map[name] = _num(row.get("Shares") or row.get("shares"))
    out = []
    for row in curr:
        name = str(row.get("Holder") or row.get("holder") or "")
        shares = _num(row.get("Shares") or row.get("shares"))
        old = prev_map.get(name)
        change = _as_pct(row.get("pctChange"))
        if change is None and shares is not None and old not in (None, 0):
            change = (shares / old - 1) * 100
        action = "本期持有"
        if change is not None:
            if change >= 80:
                action = "首次进入13F"
            elif change > 1:
                action = "加仓"
            elif change < -1:
                action = "减仓"
            else:
                action = "基本不变"
        reported = row.get("Date Reported") or row.get("date")
        pct = _as_pct(
            row.get("pctHeld") or row.get("% Out") or row.get("pctOut") or row.get("%Out")
        )
        value = _num(row.get("Value") or row.get("value"))
        out.append(
            {
                "holder": name,
                "label": _label(name),
                "shares": shares,
                "pct_out": pct,
                "value": value,
                "reported": str(reported)[:10] if reported else None,
                "change_pct": change,
                "action": action,
                "note": _explain(name),
            }
        )
    return out


def fetch_holders(symbol: str, force: bool = False) -> dict[str, Any]:
    key = f"holders:{symbol}"
    cached = flow_get(key)
    if cached and not force and _age_sec(cached[1]) < HOLDERS_TTL_SEC:
        return cached[0]

    prev_inst: list[dict[str, Any]] = []
    if cached:
        prev_inst = (cached[0].get("institutions") or [])
        # institutions in old cache may already be enriched
        if prev_inst and "Holder" not in prev_inst[0] and "shares" in prev_inst[0]:
            prev_inst = [
                {"Holder": r.get("holder"), "Shares": r.get("shares")} for r in prev_inst
            ]

    ticker = yf.Ticker(symbol)
    inst_raw = _records(getattr(ticker, "institutional_holders", None))
    major_raw = _records(getattr(ticker, "major_holders", None))
    insider_tx = _records(getattr(ticker, "insider_transactions", None))
    insider_roster = _records(getattr(ticker, "insider_roster_holders", None))

    institutions = _delta(inst_raw, prev_inst)
    majors = []
    for row in major_raw:
        # yfinance major_holders is often 2-col: value, breakdown
        vals = list(row.values())
        if len(vals) >= 2:
            majors.append({"item": str(vals[-1]), "value": str(vals[0])})
        elif vals:
            majors.append({"item": "", "value": str(vals[0])})

    insiders = []
    for row in insider_tx[:12]:
        insiders.append(
            {
                "insider": row.get("Insider") or row.get("insider"),
                "position": row.get("Position") or row.get("position"),
                "date": str(row.get("Start Date") or row.get("date") or "")[:10],
                "text": row.get("Text") or row.get("text") or row.get("Transaction") or "",
                "shares": _num(row.get("Shares") or row.get("shares")),
                "value": _num(row.get("Value") or row.get("value")),
                "note": "内部人成交看 Form 4。赠与/税务代扣不要当成看空。",
            }
        )

    payload = {
        "symbol": symbol,
        "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "lag": "机构 13F 通常滞后一个季度约 45 天；内部人 Form 4 更及时；ARK 日更。",
        "majors": majors,
        "institutions": institutions,
        "insiders": insiders,
        "insider_roster": [
            {
                "name": r.get("Name") or r.get("name"),
                "position": r.get("Position") or r.get("position"),
                "shares": _num(r.get("Most Recent Transaction") and None) or _num(r.get("Shares Owned Directly") or r.get("shares")),
                "date": str(r.get("Latest Transaction Date") or r.get("date") or "")[:10],
            }
            for r in insider_roster[:8]
        ],
    }
    flow_set(key, payload)
    return payload


def holders_bundle(force: bool = False) -> dict[str, Any]:
    ark = fetch_ark(force=force)
    tsla = fetch_holders("TSLA", force=force)
    try:
        spcx = fetch_holders("SPCX", force=force)
    except Exception as exc:
        spcx = {"symbol": "SPCX", "error": str(exc), "institutions": [], "insiders": [], "majors": []}

    extras = []
    if ark.get("ok"):
        extras.append(
            {
                "holder": "ARK Innovation ETF (ARKK)",
                "label": "ARK · ARKK",
                "shares": (ark.get("tsla") or {}).get("shares"),
                "pct_out": None,
                "value": (ark.get("tsla") or {}).get("market_value"),
                "reported": ark.get("as_of"),
                "change_pct": None,
                "action": "日更",
                "note": f"ARK 官方 CSV。TSLA 权重 {(ark.get('tsla') or {}).get('weight')}%，SPCX 权重 {(ark.get('spcx') or {}).get('weight')}%。这是少数不滞后的主动仓。",
                "symbol": "TSLA",
            }
        )
    return {"tsla": tsla, "spcx": spcx, "ark": ark, "ark_rows": extras}
