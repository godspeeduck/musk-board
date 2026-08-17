from __future__ import annotations

from typing import Any

import pandas as pd


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / period, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / period, adjust=False).mean()
    rs = gain / loss.replace(0, pd.NA)
    return 100 - (100 / (1 + rs))


def sma(close: pd.Series, period: int) -> pd.Series:
    return close.rolling(period).mean()


def relative_strength(series: pd.Series, bench: pd.Series) -> pd.Series:
    aligned = pd.concat([series.rename("a"), bench.rename("b")], axis=1).dropna()
    if aligned.empty:
        return pd.Series(dtype=float)
    a = aligned["a"] / aligned["a"].iloc[0]
    b = aligned["b"] / aligned["b"].iloc[0]
    return (a / b).rename("rs")


def last(series: pd.Series) -> float | None:
    s = series.dropna()
    if s.empty:
        return None
    return float(s.iloc[-1])


def tape_state(close: pd.Series, volume: pd.Series) -> dict[str, Any]:
    """规则占位，不是完整威科夫识别。"""
    if close.dropna().shape[0] < 60:
        return {
            "label": "不明确",
            "detail": "样本不足，无法判断结构。",
            "code": "unknown",
        }

    ma20 = last(sma(close, 20))
    ma50 = last(sma(close, 50))
    ma200 = last(sma(close, 200)) if close.dropna().shape[0] >= 200 else None
    px = last(close)
    vol = last(volume)
    vol20 = last(volume.rolling(20).mean())
    rsi14 = last(rsi(close))
    high20 = last(close.rolling(20).max())
    low20 = last(close.rolling(20).min())

    if None in (ma20, ma50, px, vol, vol20, rsi14, high20, low20):
        return {"label": "不明确", "detail": "指标未就绪。", "code": "unknown"}

    range_pct = (high20 - low20) / px if px else 0
    climax = vol > 2.0 * vol20
    stall_high = climax and px < high20 * 0.985 and px >= ma20
    washout = climax and px <= low20 * 1.01

    if stall_high and (ma200 is None or px > ma200):
        return {
            "label": "派发观察",
            "detail": "20 日高位附近放量滞涨，先当努力大于结果，不是确认派发。",
            "code": "dist_watch",
        }
    if washout and (ma200 is None or px < ma200):
        return {
            "label": "抛售观察",
            "detail": "区间低位放量，可能是高潮也可能是破位，等二次测试。",
            "code": "sc_watch",
        }
    if ma200 and px > ma50 > ma200 and rsi14 < 72:
        return {
            "label": "趋势向上",
            "detail": "价格在 50/200 日均线之上，结构偏多，RSI 尚未极端。",
            "code": "uptrend",
        }
    if ma200 and px < ma50 < ma200 and rsi14 > 28:
        return {
            "label": "趋势向下",
            "detail": "价格在 50/200 日均线之下，结构偏空。",
            "code": "downtrend",
        }
    if range_pct < 0.12:
        return {
            "label": "区间",
            "detail": "近 20 日波动收窄，更像吸筹/派发的 Phase B，方向未决。",
            "code": "range",
        }
    return {
        "label": "不明确",
        "detail": "均线纠缠或信号冲突，宁可空仓解读。",
        "code": "unknown",
    }


def pricing_regime(tsla_rs_20: float | None, tsla_rsi: float | None, spcx_rs_20: float | None) -> dict[str, Any]:
    score = 0
    parts = []
    if tsla_rs_20 is not None:
        if tsla_rs_20 > 1.04:
            score += 1
            parts.append("TSLA 20日相对纳指偏强")
        elif tsla_rs_20 < 0.96:
            score -= 1
            parts.append("TSLA 20日相对纳指偏弱")
    if spcx_rs_20 is not None:
        if spcx_rs_20 > 1.04:
            score += 1
            parts.append("SPCX 20日相对纳指偏强")
        elif spcx_rs_20 < 0.96:
            score -= 1
            parts.append("SPCX 20日相对纳指偏弱")
    if tsla_rsi is not None:
        if tsla_rsi >= 68:
            score += 1
            parts.append("TSLA RSI 偏热")
        elif tsla_rsi <= 35:
            score -= 1
            parts.append("TSLA RSI 偏冷")

    if score >= 2:
        label, code = "乐观", "bull"
    elif score <= -2:
        label, code = "偏悲观", "bear"
    else:
        label, code = "中性", "base"

    return {
        "label": label,
        "code": code,
        "detail": "；".join(parts) or "价格行为中性",
        "caveat": "这是价格行为代理，不是基本面结论，也不等于情景页的中性假设。",
    }
