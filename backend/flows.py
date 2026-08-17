from __future__ import annotations

import csv
import io
import re
from datetime import datetime, timezone
from typing import Any

import httpx

from config import ARK_TTL_SEC, PERP_TTL_SEC
from db import flow_get, flow_set


def _age_sec(updated_at: str) -> float:
    try:
        ts = datetime.fromisoformat(updated_at)
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - ts).total_seconds()
    except Exception:
        return 10**9


ARK_URLS = [
    "https://assets.ark-funds.com/fund-documents/funds-etf-csv/ARK_INNOVATION_ETF_ARKK_HOLDINGS.csv",
    "https://ark-funds.com/wp-content/uploads/funds-etf-csv/ARK_INNOVATION_ETF_ARKK_HOLDINGS.csv",
]


def fetch_ark(force: bool = False) -> dict[str, Any]:
    cached = flow_get("arkk")
    if cached and not force and _age_sec(cached[1]) < ARK_TTL_SEC:
        return cached[0]

    last_error = None
    for url in ARK_URLS:
        try:
            with httpx.Client(timeout=12.0, follow_redirects=True) as client:
                resp = client.get(url, headers={"User-Agent": "musk-board/0.1"})
                resp.raise_for_status()
            text = resp.text
            reader = csv.DictReader(io.StringIO(text))
            holdings: dict[str, dict[str, Any]] = {}
            as_of = None
            for row in reader:
                norm = { (k or "").strip().lower(): v for k, v in row.items() }
                ticker = str(norm.get("ticker") or "").strip().upper()
                date = str(norm.get("date") or "").strip()
                if re.match(r"\d{1,2}/\d{1,2}/\d{4}", date):
                    as_of = date
                if ticker in {"TSLA", "SPCX"}:
                    holdings[ticker] = {
                        "ticker": ticker,
                        "shares": _num(norm.get("shares")),
                        "weight": _num(norm.get("weight (%)") or norm.get("weight(%)") or norm.get("weight")),
                        "market_value": _num(
                            norm.get("market value ($)") or norm.get("market value") or norm.get("value")
                        ),
                    }
            tsla = holdings.get("TSLA")
            payload = {
                "ok": True,
                "as_of": as_of,
                "source": "ARKK 官方持仓 CSV",
                "lag": "日更，相对 13F 及时",
                "tsla": tsla,
                "spcx": holdings.get("SPCX"),
                "note": "ARK 是少数每日披露持仓的机构。权重变化看趋势，不看一天噪声。",
            }
            flow_set("arkk", payload)
            return payload
        except Exception as exc:
            last_error = str(exc)

    payload = {
        "ok": False,
        "as_of": None,
        "source": "ARKK 官方持仓 CSV",
        "lag": "日更",
        "tsla": None,
        "note": "未能拉取 ARK 持仓，首页资金栏用 ARKK 价格作代理。",
        "error": last_error,
    }
    flow_set("arkk", payload)
    return payload


def _num(v: Any) -> float | None:
    if v is None:
        return None
    s = str(v).replace(",", "").replace("%", "").replace("$", "").strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def fetch_perps(force: bool = False) -> dict[str, Any]:
    cached = flow_get("perps")
    if cached and not force and _age_sec(cached[1]) < PERP_TTL_SEC:
        return cached[0]

    payload = {
        "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "TSLA": _symbol_perps("TSLA", "TSLAUSDT", "TSLA"),
        "SPCX": _symbol_perps("SPCX", "SPCXUSDT", "SPCX"),
        "note": "永续是合成仓位，不是股东名册。用来看 24 小时杠杆拥挤，服务日线短线。",
        "how_to_read": [
            "资金费率持续为正：多头在付费，偏多头拥挤。",
            "持仓量上升 + 价格上涨：趋势跟随加杠杆，不是筹码锁定。",
            "持仓量上升 + 价格下跌：空头在堆积，注意轧空。",
            "多空人数比 > 55%：散户偏多，短线不宜追。",
            "基差（标记价相对指数）过大：合约脱离现货，回拉风险高。",
            "币安和 HL 方向一致，信号更硬；只一边极端，当成局部赌性。",
        ],
    }
    flow_set("perps", payload)
    return payload


def _symbol_perps(equity: str, binance_symbol: str, hl_name: str) -> dict[str, Any]:
    bn = _binance_perp(binance_symbol)
    hl = _hyperliquid_perp(hl_name)
    return {
        "equity": equity,
        "binance": bn,
        "hyperliquid": hl,
        "crowding": _crowding(bn, hl),
    }


def _binance_perp(symbol: str) -> dict[str, Any]:
    try:
        with httpx.Client(timeout=8.0) as client:
            prem = client.get("https://fapi.binance.com/fapi/v1/premiumIndex", params={"symbol": symbol})
            oi = client.get("https://fapi.binance.com/fapi/v1/openInterest", params={"symbol": symbol})
            fund = client.get("https://fapi.binance.com/fapi/v1/fundingRate", params={"symbol": symbol, "limit": 21})
            oi_hist = client.get(
                "https://fapi.binance.com/futures/data/openInterestHist",
                params={"symbol": symbol, "period": "1d", "limit": 8},
            )
            ls = client.get(
                "https://fapi.binance.com/futures/data/globalLongShortAccountRatio",
                params={"symbol": symbol, "period": "1d", "limit": 3},
            )
            taker = client.get(
                "https://fapi.binance.com/futures/data/takerlongshortRatio",
                params={"symbol": symbol, "period": "1d", "limit": 3},
            )
        prem.raise_for_status()
        oi.raise_for_status()
        p = prem.json()
        o = oi.json()
        funding = _num(p.get("lastFundingRate"))
        mark = _num(p.get("markPrice"))
        index = _num(p.get("indexPrice"))
        basis = None
        if mark is not None and index not in (None, 0):
            basis = (mark / index - 1) * 100
        funds = fund.json() if fund.status_code == 200 else []
        fund_avg = None
        if isinstance(funds, list) and funds:
            vals = [_num(x.get("fundingRate")) for x in funds if _num(x.get("fundingRate")) is not None]
            if vals:
                fund_avg = sum(vals) / len(vals) * 100
        oi_now = _num(o.get("openInterest"))
        oi_chg = None
        hist = oi_hist.json() if oi_hist.status_code == 200 else []
        if isinstance(hist, list) and len(hist) >= 2:
            prev = _num(hist[-2].get("sumOpenInterest"))
            last = _num(hist[-1].get("sumOpenInterest")) or oi_now
            if prev not in (None, 0) and last is not None:
                oi_chg = (last / prev - 1) * 100
        long_ratio = None
        ls_j = ls.json() if ls.status_code == 200 else []
        if isinstance(ls_j, list) and ls_j:
            long_ratio = _num(ls_j[-1].get("longAccount"))
            if long_ratio is not None and long_ratio <= 1:
                long_ratio *= 100
        taker_ratio = None
        tk = taker.json() if taker.status_code == 200 else []
        if isinstance(tk, list) and tk:
            taker_ratio = _num(tk[-1].get("buySellRatio"))
        return {
            "ok": True,
            "venue": "Binance",
            "symbol": symbol,
            "mark": mark,
            "index": index,
            "basis_pct": basis,
            "funding": None if funding is None else funding * 100,
            "funding_avg_30": fund_avg,
            "open_interest": oi_now,
            "oi_change_1d": oi_chg,
            "long_account_pct": long_ratio,
            "taker_buy_sell": taker_ratio,
        }
    except Exception as exc:
        return {"ok": False, "venue": "Binance", "symbol": symbol, "error": str(exc)}


def _hyperliquid_perp(name: str) -> dict[str, Any]:
    target = name.upper()
    for dex in ("xyz", ""):
        body: dict[str, Any] = {"type": "metaAndAssetCtxs"}
        if dex:
            body["dex"] = dex
        try:
            with httpx.Client(timeout=8.0) as client:
                resp = client.post("https://api.hyperliquid.xyz/info", json=body)
                resp.raise_for_status()
            meta, ctxs = resp.json()
            universe = meta.get("universe") or []
            for i, asset in enumerate(universe):
                raw = str(asset.get("name") or "").upper()
                if raw == target or raw.endswith(target) or raw.endswith(":" + target):
                    ctx = ctxs[i] if i < len(ctxs) else {}
                    funding = _num(ctx.get("funding"))
                    mark = _num(ctx.get("markPx"))
                    oracle = _num(ctx.get("oraclePx"))
                    basis = None
                    if mark is not None and oracle not in (None, 0):
                        basis = (mark / oracle - 1) * 100
                    return {
                        "ok": True,
                        "venue": "Hyperliquid",
                        "symbol": str(asset.get("name"))
                        if ":" in str(asset.get("name") or "")
                        else (f"{dex}:{asset.get('name')}" if dex else str(asset.get("name"))),
                        "mark": mark,
                        "index": oracle,
                        "basis_pct": basis,
                        "funding": None if funding is None else funding * 100,
                        "open_interest": _num(ctx.get("openInterest")),
                        "day_notional": _num(ctx.get("dayNtlVlm")),
                        "prev_px": _num(ctx.get("prevDayPx")),
                    }
        except Exception:
            continue
    return {"ok": False, "venue": "Hyperliquid", "symbol": f"xyz:{name}", "error": f"未找到 {name} 永续"}


def _crowding(bn: dict[str, Any], hl: dict[str, Any]) -> dict[str, Any]:
    score = 0.0
    parts: list[str] = []
    src = bn if bn.get("ok") else hl
    funding = src.get("funding") if src.get("ok") else None
    if funding is None and hl.get("ok"):
        funding = hl.get("funding")
    if funding is not None:
        if funding > 0.03:
            score += 0.4
            parts.append(f"费率 {funding:.4f}% 偏多")
        elif funding < -0.03:
            score -= 0.4
            parts.append(f"费率 {funding:.4f}% 偏空")
        else:
            parts.append(f"费率 {funding:.4f}% 中性")
    oi_chg = bn.get("oi_change_1d") if bn.get("ok") else None
    if oi_chg is not None:
        if oi_chg > 8:
            score += 0.2
            parts.append(f"OI 日增 {oi_chg:.1f}%")
        elif oi_chg < -8:
            score -= 0.15
            parts.append(f"OI 日减 {oi_chg:.1f}%")
    long_pct = bn.get("long_account_pct") if bn.get("ok") else None
    if long_pct is not None:
        if long_pct >= 65:
            score += 0.5
            parts.append(f"多头账户 {long_pct:.1f}%")
        elif long_pct >= 56:
            score += 0.25
            parts.append(f"多头账户 {long_pct:.1f}%")
        elif long_pct <= 44:
            score -= 0.25
            parts.append(f"多头账户 {long_pct:.1f}%")
    basis = src.get("basis_pct") if src.get("ok") else None
    if basis is not None:
        if basis > 0.35:
            score += 0.1
            parts.append(f"基差 +{basis:.2f}%")
        elif basis < -0.35:
            score -= 0.1
            parts.append(f"基差 {basis:.2f}%")

    if score >= 0.35:
        label, code = "多头拥挤", "long"
        hint = "短线不宜追多。等费率回落或 OI 去杠杆，再看主线要不要接。"
    elif score <= -0.35:
        label, code = "空头拥挤", "short"
        hint = "轧空风险上升。空头拥挤不等于基本面转好，只说杠杆结构。"
    else:
        label, code = "拥挤度中性", "neutral"
        hint = "合约没有一边倒。短线看盘面结构，中线仍看台账和财报。"
    return {"label": label, "code": code, "score": round(score, 2), "detail": "；".join(parts) or "样本不足", "hint": hint}


def summarize_tape_strip(arkk_change: float | None, ark: dict[str, Any], perps: dict[str, Any]) -> dict[str, Any]:
    if ark.get("ok") and ark.get("tsla") and ark["tsla"].get("weight") is not None:
        spcx = ark.get("spcx") or {}
        spcx_w = spcx.get("weight")
        extra = f" · SPCX {spcx_w:.2f}%" if isinstance(spcx_w, (int, float)) else ""
        fund_label = f"ARK TSLA {ark['tsla']['weight']:.2f}%{extra}"
        fund_detail = f"报告日 {ark.get('as_of') or '—'} · 日更"
    elif arkk_change is not None:
        direction = "强" if arkk_change > 0.6 else "弱" if arkk_change < -0.6 else "中性"
        fund_label = f"ARKK {direction}"
        fund_detail = "持仓 CSV 未取到，暂用 ARKK 价格代理"
    else:
        fund_label = "资金待接入"
        fund_detail = "ARK / 13F 尚未形成可读信号"

    tsla = (perps.get("TSLA") or {}).get("crowding") or {}
    if tsla.get("label"):
        perp_label = f"TSLA {tsla['label']}"
        perp_detail = tsla.get("detail") or ""
        crowded = tsla.get("code") == "long"
    else:
        perp_label, perp_detail, crowded = "合约待接入", "币安 / HL 未就绪", None

    return {
        "fund": {"label": fund_label, "detail": fund_detail},
        "perp": {"label": perp_label, "detail": perp_detail, "crowded": crowded},
    }
