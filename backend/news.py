from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

import feedparser

from config import NEWS_FEEDS, NEWS_TTL_SEC
from db import get_db, list_news, meta_get, meta_set, upsert_news
from translate import translate_zh

THEME_WORDS = {
    "fsd": r"fsd|robotaxi|unsupervised|full self.?driving|自动驾驶|无人驾驶|cybercab",
    "optimus": r"optimus|humanoid|人形",
    "energy": r"megapack|energy storage|储能|电芯|catl|lfp|4680",
    "starlink": r"starlink|星链",
    "starship": r"starship|super heavy|starbase|猎鹰|falcon",
    "space_compute": r"xai|grok|colossus|data center|orbital|太空算力|超算",
}

TICKER_WORDS = {
    "TSLA": r"\btesla\b|特斯拉|\btsla\b|elon(?!.*(space|starship|spacex))",
    "SPCX": r"\bspacex\b|space x|太空探索|\bspcx\b|starlink|starship|xai|\bgrok\b",
    "NVDA": r"nvidia|英伟达|\bnvda\b|gpu",
    "RKLB": r"rocket lab|火箭实验室|\brklb\b",
    "INTC": r"\bintel\b|英特尔|terafab",
}

GUIDANCE = re.compile(
    r"will (be|launch|deliver|start)|by the end|next year|timeline|i think|coming soon|"
    r"预计|明年|年底|指引|时间表|将在",
    re.I,
)
PROOF = re.compile(
    r"launched|delivered|approved|record|completed|success|beat|missed|"
    r"交付|获批|成功|创纪录|公布财报|发射成功",
    re.I,
)
CAPITAL = re.compile(r"offering|buyback|capex|13f|holding|融资|回购|减持|增持|资本开支", re.I)
REGULATORY = re.compile(
    r"\bnhtsa\b|\bfaa\b|\bfcc\b|\bsec\b|\bdoj\b|regulat|调查|监管|许可|诉讼",
    re.I,
)
ORG = re.compile(r"resign|appoint|cfo|hired|离职|任命|裁员|加入", re.I)
NOISE = re.compile(
    r"giveaway|memes?|what if|opinion:|podcast|how to trade|"
    r"cards against humanity|monument|honor'|celebrity|joke",
    re.I,
)

MUSK_RE = re.compile(r"\b(elon|musk|马斯克)\b", re.I)


def _parse_date(entry: dict[str, Any]) -> str | None:
    raw = entry.get("published") or entry.get("updated") or ""
    if not raw:
        return None
    try:
        dt = parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat(timespec="seconds")
    except Exception:
        return None


def _themes(text: str) -> list[str]:
    return [k for k, pat in THEME_WORDS.items() if re.search(pat, text, re.I)]


def _tickers(text: str) -> list[str]:
    hits = [k for k, pat in TICKER_WORDS.items() if re.search(pat, text, re.I)]
    if not hits and MUSK_RE.search(text):
        hits = ["TSLA", "SPCX"]
    return hits or ["TSLA"]


def classify(title: str, summary: str) -> dict[str, Any]:
    text = f"{title} {summary}"
    if NOISE.search(text) and not PROOF.search(text):
        return {"category": "噪音", "kind": "narrative", "is_noise": True}
    if REGULATORY.search(text):
        return {"category": "监管", "kind": "fact", "is_noise": False}
    if CAPITAL.search(text):
        return {"category": "资本", "kind": "fact", "is_noise": False}
    if ORG.search(text):
        return {"category": "组织", "kind": "fact", "is_noise": False}
    if PROOF.search(text):
        return {"category": "实证", "kind": "fact", "is_noise": False}
    if GUIDANCE.search(text) or MUSK_RE.search(text):
        return {"category": "指引", "kind": "narrative", "is_noise": False}
    return {"category": "叙事", "kind": "narrative", "is_noise": False}


def _relevant(title: str, summary: str) -> bool:
    # RSS 摘要常夹带相关文章，相关性只看标题。
    _ = summary
    if MUSK_RE.search(title):
        return True
    return any(re.search(p, title, re.I) for p in TICKER_WORDS.values())


def refresh_news(force: bool = False) -> dict[str, Any]:
    last = meta_get("news_refreshed_at")
    if last and not force:
        try:
            ts = datetime.fromisoformat(last)
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            if (datetime.now(timezone.utc) - ts).total_seconds() < NEWS_TTL_SEC:
                return {"skipped": True, "count": len(list_news(20))}
        except Exception:
            pass

    if force:
        with get_db() as db:
            db.execute("DELETE FROM news_items")

    items: list[dict[str, Any]] = []
    errors: list[str] = []
    for feed in NEWS_FEEDS:
        try:
            parsed = feedparser.parse(feed["url"])
            for entry in parsed.entries[:25]:
                title = (entry.get("title") or "").strip()
                summary = re.sub(r"<[^>]+>", "", entry.get("summary") or "")
                if not title or not _relevant(title, summary):
                    continue
                url = entry.get("link") or ""
                uid = hashlib.sha1(f"{feed['id']}|{url or title}".encode()).hexdigest()[:16]
                cls = classify(title, summary)
                items.append(
                    {
                        "id": uid,
                        "source": feed["name"],
                        "title": title,
                        "summary": summary[:400],
                        "title_zh": translate_zh(title),
                        "summary_zh": translate_zh(summary[:280]) if summary else "",
                        "url": url,
                        "published_at": _parse_date(entry),
                        "category": cls["category"],
                        "kind": cls["kind"],
                        "tickers": _tickers(f"{title} {summary}"),
                        "related_themes": _themes(f"{title} {summary}"),
                        "is_noise": cls["is_noise"],
                    }
                )
        except Exception as exc:
            errors.append(f"{feed['id']}: {exc}")

    upsert_news(items)
    meta_set("news_refreshed_at", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    return {"skipped": False, "count": len(items), "errors": errors}


def signals(limit: int = 40, include_noise: bool = True) -> list[dict[str, Any]]:
    return list_news(limit=limit, include_noise=include_noise)
