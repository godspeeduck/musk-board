from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from config import ACCOUNTS, APP_NAME, APP_VERSION, MEDIA_SOURCES, TIER_LABEL
from db import init_db
from digest import (
    build_digest,
    checkpoints_upcoming,
    ledger_payload,
    scenario_payload,
    universe_payload,
    weekend_mode,
)
from flows import fetch_ark, fetch_perps, summarize_tape_strip
from holders import holders_bundle
from market import fetch_quotes, fetch_tape
from news import refresh_news, signals as load_signals
from musk_x import fetch_musk_x
from ops import fetch_ops
from research import research_payload

app = FastAPI(title=APP_NAME, version=APP_VERSION)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    init_db()


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"ok": True, "name": APP_NAME, "version": APP_VERSION}


@app.get("/api/meta")
def meta() -> dict[str, Any]:
    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "weekend": weekend_mode(),
        "tiers": TIER_LABEL,
        "accounts": ACCOUNTS,
        "media": MEDIA_SOURCES,
        "kinds": {
            "fact": "事实",
            "narrative": "叙事",
            "speculation": "猜测",
        },
    }


@app.get("/api/quotes")
def quotes(force: bool = False) -> dict[str, Any]:
    return fetch_quotes(force=force)


@app.get("/api/universe")
def universe(force: bool = False) -> dict[str, Any]:
    q = fetch_quotes(force=force)
    return {"as_of": q.get("as_of"), "items": universe_payload(q)}


@app.get("/api/ledger")
def ledger() -> dict[str, Any]:
    return {"items": ledger_payload()}


@app.get("/api/scenarios")
def scenarios() -> dict[str, Any]:
    return {"weekend": weekend_mode(), "items": scenario_payload()}


@app.get("/api/checkpoints")
def checkpoints() -> dict[str, Any]:
    return {"items": checkpoints_upcoming(n=8)}


@app.get("/api/signals")
def signals(include_noise: bool = True, limit: int = 60) -> dict[str, Any]:
    try:
        refresh_news(force=False)
    except Exception:
        pass
    items = load_signals(limit=limit, include_noise=include_noise)
    return {
        "items": items,
        "noise_count": sum(1 for s in items if s.get("is_noise")),
        "accounts": ACCOUNTS,
        "media": MEDIA_SOURCES,
    }


@app.get("/api/tape/{symbol}")
def tape(symbol: str, period: str = Query(default="1y", pattern="^(6mo|1y|2y)$")) -> dict[str, Any]:
    try:
        return fetch_tape(symbol.upper(), period=period)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/flows")
def flows(force: bool = False) -> dict[str, Any]:
    q = fetch_quotes(force=False)
    ark = fetch_ark(force=force)
    perps = fetch_perps(force=force)
    holders = holders_bundle(force=force)
    arkk_change = (q.get("arkk") or {}).get("change_pct")
    strip = summarize_tape_strip(arkk_change, ark, perps)
    return {"ark": ark, "perps": perps, "holders": holders, "arkk": q.get("arkk"), "strip": strip}


@app.get("/api/research")
def research() -> dict[str, Any]:
    return research_payload()


@app.get("/api/ops")
def ops(force: bool = False) -> dict[str, Any]:
    return fetch_ops(force=force)


@app.get("/api/x")
def musk_x(force: bool = False) -> dict[str, Any]:
    return fetch_musk_x(force=force)


@app.get("/api/digest")
def digest(force: bool = False) -> dict[str, Any]:
    q = fetch_quotes(force=force)
    try:
        refresh_news(force=force)
    except Exception:
        pass
    news = load_signals(limit=50, include_noise=True)
    try:
        tsla_tape = fetch_tape("TSLA", period="1y")
        state = tsla_tape.get("state")
    except Exception:
        state = {"label": "不明确", "detail": "盘面未就绪", "code": "unknown"}
    ark = fetch_ark(force=force)
    perps = fetch_perps(force=force)
    arkk_change = (q.get("arkk") or {}).get("change_pct")
    strip = summarize_tape_strip(arkk_change, ark, perps)
    return build_digest(q, news, state, strip)


@app.post("/api/refresh")
def refresh() -> dict[str, Any]:
    q = fetch_quotes(force=True)
    news = refresh_news(force=True)
    ark = fetch_ark(force=True)
    perps = fetch_perps(force=True)
    holders = holders_bundle(force=True)
    ops = fetch_ops(force=True)
    xfeed = fetch_musk_x(force=True)
    return {
        "quotes": q.get("as_of"),
        "news": news,
        "ark_ok": bool(ark.get("ok")),
        "holders": {
            "tsla": bool((holders.get("tsla") or {}).get("institutions")),
            "spcx": bool((holders.get("spcx") or {}).get("institutions")),
        },
        "perps": {
            "tsla": bool(((perps.get("TSLA") or {}).get("binance") or {}).get("ok")),
            "spcx": bool(((perps.get("SPCX") or {}).get("binance") or {}).get("ok")),
        },
        "ops": {
            "launches": bool((ops.get("launches") or {}).get("ok")),
            "starlink": bool((ops.get("starlink") or {}).get("ok")),
        },
        "x": {"ok": bool(xfeed.get("ok")), "posts": (xfeed.get("stats") or {}).get("n")},
    }
