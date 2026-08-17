from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any

import pandas as pd
import yfinance as yf

from config import (
    ARKK,
    BENCHMARK,
    HISTORY_TTL_SEC,
    INSTRUMENTS,
    QQQ,
    QUOTE_TTL_SEC,
)
from db import cache_get, cache_set
from indicators import last, relative_strength, rsi, sma, tape_state

PUBLIC_YAHOO = [i["yahoo"] for i in INSTRUMENTS if i.get("yahoo")]
ALL_YAHOO = PUBLIC_YAHOO + [BENCHMARK, QQQ, ARKK]


def _age_sec(updated_at: str) -> float:
    try:
        ts = datetime.fromisoformat(updated_at)
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - ts).total_seconds()
    except Exception:
        return 10**9


def _bar_date(idx: Any) -> str:
    ts = pd.Timestamp(idx)
    if ts.tzinfo is not None:
        ts = ts.tz_convert("UTC").tz_localize(None)
    return ts.strftime("%Y-%m-%d")


def _clean(v: Any) -> float | None:
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if math.isnan(f) or math.isinf(f):
        return None
    return f


def _history_frame(symbol: str, period: str = "2y") -> pd.DataFrame:
    cached = cache_get("history_cache", f"{symbol}:{period}")
    if cached and _age_sec(cached[1]) < HISTORY_TTL_SEC:
        df = pd.DataFrame(cached[0]["rows"])
        if not df.empty:
            df["date"] = pd.to_datetime(df["date"])
            return df

    ticker = yf.Ticker(symbol)
    hist = ticker.history(period=period, auto_adjust=True)
    if hist is None or hist.empty:
        if cached:
            df = pd.DataFrame(cached[0]["rows"])
            df["date"] = pd.to_datetime(df["date"])
            return df
        return pd.DataFrame(columns=["date", "open", "high", "low", "close", "volume"])

    hist = hist.rename(columns=str.lower)
    rows = []
    for idx, row in hist.iterrows():
        rows.append(
            {
                "date": _bar_date(idx),
                "open": _clean(row.get("open")),
                "high": _clean(row.get("high")),
                "low": _clean(row.get("low")),
                "close": _clean(row.get("close")),
                "volume": _clean(row.get("volume")),
            }
        )
    payload = {"rows": rows}
    cache_set("history_cache", f"{symbol}:{period}", payload)
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    return df


def _quote_from_history(df: pd.DataFrame) -> dict[str, Any]:
    if df.empty:
        return {"price": None, "prev": None, "change_pct": None}
    close = df["close"].dropna()
    if close.empty:
        return {"price": None, "prev": None, "change_pct": None}
    price = float(close.iloc[-1])
    prev = float(close.iloc[-2]) if len(close) > 1 else None
    change = None if prev in (None, 0) else (price / prev - 1) * 100
    return {"price": price, "prev": prev, "change_pct": change}


def _rs_n(series: pd.Series, bench: pd.Series, days: int) -> float | None:
    a = series.dropna().tail(days + 1)
    b = bench.dropna().tail(days + 1)
    rs = relative_strength(a, b)
    return last(rs)


def _store_history(symbol: str, period: str, hist: pd.DataFrame) -> None:
    if hist is None or hist.empty:
        return
    hist = hist.rename(columns=str.lower)
    rows = []
    for idx, row in hist.iterrows():
        rows.append(
            {
                "date": _bar_date(idx),
                "open": _clean(row.get("open")),
                "high": _clean(row.get("high")),
                "low": _clean(row.get("low")),
                "close": _clean(row.get("close")),
                "volume": _clean(row.get("volume")),
            }
        )
    cache_set("history_cache", f"{symbol}:{period}", {"rows": rows})


def _prefetch_histories(period: str = "2y", force: bool = False) -> None:
    symbols = list(dict.fromkeys(ALL_YAHOO))
    missing = []
    for symbol in symbols:
        cached = cache_get("history_cache", f"{symbol}:{period}")
        if force or cached is None or _age_sec(cached[1]) >= HISTORY_TTL_SEC:
            missing.append(symbol)
    if not missing:
        return
    data = yf.download(
        missing,
        period=period,
        group_by="ticker",
        auto_adjust=True,
        threads=True,
        progress=False,
    )
    if data is None or data.empty:
        return
    if len(missing) == 1:
        _store_history(missing[0], period, data)
        return
    for symbol in missing:
        try:
            if isinstance(data.columns, pd.MultiIndex):
                if symbol in data.columns.get_level_values(0):
                    _store_history(symbol, period, data[symbol].copy())
                elif symbol in data.columns.get_level_values(1):
                    _store_history(symbol, period, data.xs(symbol, axis=1, level=1).copy())
            else:
                _store_history(symbol, period, data.copy())
        except Exception:
            continue


def fetch_quotes(force: bool = False) -> dict[str, Any]:
    cached = cache_get("quote_cache", "__bundle__")
    if cached and not force and _age_sec(cached[1]) < QUOTE_TTL_SEC:
        return cached[0]

    _prefetch_histories("2y", force=force)
    bench_df = _history_frame(BENCHMARK, "2y")
    qqq_df = _history_frame(QQQ, "6mo")
    arkk_df = _history_frame(ARKK, "6mo")
    bench_close = bench_df["close"] if not bench_df.empty else pd.Series(dtype=float)

    items = []
    tsla_rs20 = tsla_rsi = spcx_rs20 = None

    for inst in INSTRUMENTS:
        yahoo = inst.get("yahoo")
        if not yahoo:
            items.append(
                {
                    **{k: inst[k] for k in ("id", "name", "name_zh", "tier", "kind", "market", "theme", "horizon", "transmission")},
                    "price": None,
                    "change_pct": None,
                    "rel_ndx_20d": None,
                    "rsi14": None,
                    "stale": False,
                }
            )
            continue
        try:
            df = _history_frame(yahoo, "2y")
            q = _quote_from_history(df)
            close = df["close"] if not df.empty else pd.Series(dtype=float)
            rs20 = _rs_n(close, bench_close, 20) if not bench_df.empty else None
            rsi14 = last(rsi(close)) if not df.empty else None
            rec = {
                **{k: inst[k] for k in ("id", "name", "name_zh", "tier", "kind", "market", "theme", "horizon", "transmission")},
                "price": q["price"],
                "change_pct": q["change_pct"],
                "rel_ndx_20d": rs20,
                "rsi14": rsi14,
                "stale": False,
            }
            items.append(rec)
            if inst["id"] == "TSLA":
                tsla_rs20, tsla_rsi = rs20, rsi14
            if inst["id"] == "SPCX":
                spcx_rs20 = rs20
        except Exception as exc:
            items.append(
                {
                    **{k: inst[k] for k in ("id", "name", "name_zh", "tier", "kind", "market", "theme", "horizon", "transmission")},
                    "price": None,
                    "change_pct": None,
                    "rel_ndx_20d": None,
                    "rsi14": None,
                    "stale": True,
                    "error": str(exc),
                }
            )

    bundle = {
        "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "benchmark": {
            "symbol": BENCHMARK,
            "name": "纳斯达克100",
            **_quote_from_history(bench_df),
        },
        "qqq": {"symbol": QQQ, "name": "纳指ETF", **_quote_from_history(qqq_df)},
        "arkk": {"symbol": ARKK, "name": "ARK创新", **_quote_from_history(arkk_df)},
        "items": items,
        "tsla_rs20": tsla_rs20,
        "tsla_rsi": tsla_rsi,
        "spcx_rs20": spcx_rs20,
    }
    cache_set("quote_cache", "__bundle__", bundle)
    return bundle


def fetch_tape(symbol: str, period: str = "1y") -> dict[str, Any]:
    inst = next((i for i in INSTRUMENTS if i["id"] == symbol), None)
    if inst is None or not inst.get("yahoo"):
        raise ValueError("只对有行情的标的提供盘面")

    df = _history_frame(inst["yahoo"], "2y")
    bench = _history_frame(BENCHMARK, "2y")
    if df.empty:
        return {"symbol": symbol, "bars": [], "error": "暂无行情"}

    close = df["close"]
    volume = df["volume"]
    if not bench.empty:
        a = df.set_index(pd.to_datetime(df["date"]))["close"]
        b = bench.set_index(pd.to_datetime(bench["date"]))["close"]
        rs_series = relative_strength(a, b)
    else:
        rs_series = pd.Series(dtype=float)
    rsi_series = rsi(close)
    ma20 = sma(close, 20)
    ma50 = sma(close, 50)
    ma200 = sma(close, 200)

    rsi_map = {
        pd.Timestamp(df.iloc[i]["date"]).strftime("%Y-%m-%d"): _clean(rsi_series.iloc[i])
        for i in range(len(df))
    }
    ma20_map = {
        pd.Timestamp(df.iloc[i]["date"]).strftime("%Y-%m-%d"): _clean(ma20.iloc[i])
        for i in range(len(df))
    }
    ma50_map = {
        pd.Timestamp(df.iloc[i]["date"]).strftime("%Y-%m-%d"): _clean(ma50.iloc[i])
        for i in range(len(df))
    }
    ma200_map = {
        pd.Timestamp(df.iloc[i]["date"]).strftime("%Y-%m-%d"): _clean(ma200.iloc[i])
        for i in range(len(df))
    }
    if not rs_series.empty:
        rs_map = {pd.Timestamp(i).strftime("%Y-%m-%d"): _clean(v) for i, v in rs_series.items()}
    else:
        rs_map = {}

    n = 400 if period == "2y" else 260 if period == "1y" else 130
    cut = df.dropna(subset=["close"]).tail(n)
    bars = []
    for _, row in cut.iterrows():
        d = pd.Timestamp(row["date"]).strftime("%Y-%m-%d")
        bars.append(
            {
                "date": d,
                "open": _clean(row["open"]),
                "high": _clean(row["high"]),
                "low": _clean(row["low"]),
                "close": _clean(row["close"]),
                "volume": _clean(row["volume"]),
                "rsi": rsi_map.get(d),
                "rs": rs_map.get(d),
                "ma20": ma20_map.get(d),
                "ma50": ma50_map.get(d),
                "ma200": ma200_map.get(d),
            }
        )

    q = _quote_from_history(df)
    state = tape_state(close, volume)
    return {
        "symbol": symbol,
        "name": inst["name_zh"],
        "price": q["price"],
        "change_pct": q["change_pct"],
        "rsi14": last(rsi_series),
        "rel_ndx_20d": _rs_n(close, bench["close"], 20) if not bench.empty else None,
        "rel_ndx_60d": _rs_n(close, bench["close"], 60) if not bench.empty else None,
        "ma20": last(ma20),
        "ma50": last(ma50),
        "ma200": last(ma200),
        "state": state,
        "bars": bars,
        "note": "威科夫阶段是规则辅助标签，不是自动 Phase 识别。回测尚未纳入，指标先只展示 RSI / 均线 / 相对纳指。",
    }
