"""Elon Musk X activity.

Profile HTML (logged-out) yields recent status IDs. Fixup via FixTweet/fxtwitter.
Following/unfollowing *who* is not available without an X login; we only snapshot counts.
"""

from __future__ import annotations

import json
import re
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any
import httpx

from db import flow_get, flow_set, get_db, utcnow
from translate import translate_zh

TTL_SEC = 8 * 60
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 musk-board/0.1"
PROFILE = "https://x.com/elonmusk"
FX_USER = "https://api.fxtwitter.com/elonmusk"
FX_STATUS = "https://api.fxtwitter.com/status/{id}"
GQL_USER = "https://api.twitter.com/graphql/G3KGOASz96M-Qu0nwmGXNg/UserByScreenName"
BEARER = (
    "AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D"
    "1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA"
)
SNOWFLAKE_EPOCH = 1288834974657

THEMES = {
    "tesla": (r"\btesla\b|model [3ysx]|cybertruck|gigafactory|特斯拉", "Tesla"),
    "fsd": (r"\bfsd\b|full self.?driving|unsupervised|自动驾驶", "FSD"),
    "robotaxi": (r"robotaxi|cybercab|rovo|无人出租", "Robotaxi"),
    "spacex": (r"\bspacex\b|falcon|dragon|霍克", "SpaceX"),
    "starship": (r"starship|super heavy|starbase|火星|mars\b", "Starship / 火星"),
    "starlink": (r"starlink|星链", "星链"),
    "xai": (r"\bxai\b|\bgrok\b|colossus|grok build", "xAI / Grok"),
    "terafab": (r"terafab|芯片厂|晶圆", "Terafab"),
    "energy": (r"megapack|储能|solar|电池|4680", "能源"),
    "neuralink": (r"neuralink|脑机", "Neuralink"),
    "x_platform": (r"\bcommunity note|\bx\.com\b|advertis|广告|审核", "X 平台"),
    "politics": (r"\btrump\b|\bvance\b|\bcongress\b|\bsenate\b|(?<!@)(?<!_)\bdoge\b|关税|选举|移民", "政治"),
}

INVEST = {"tesla", "fsd", "robotaxi", "spacex", "starship", "starlink", "xai", "terafab", "energy", "neuralink"}
LOW_SIGNAL = re.compile(r"^(yes|yeah|indeed|true|this|exactly|💯|👍|\+|lol|lmao)\W*$", re.I)
PROMISE = re.compile(
    r"\bwill\b|coming soon|next (week|month|year)|by (the end|20\d{2})|即将|明年|年底|下周",
    re.I,
)
MENTION = re.compile(r"@([A-Za-z0-9_]{2,20})")


def _client() -> httpx.Client:
    return httpx.Client(timeout=16.0, headers={"User-Agent": UA}, follow_redirects=True)


def _snow_ms(sid: str) -> int:
    return (int(sid) >> 22) + SNOWFLAKE_EPOCH


def _iso(ts: int | float) -> str:
    if ts > 1e12:
        ts = ts / 1000.0
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat(timespec="seconds")


def _themes(text: str) -> list[str]:
    return [k for k, (pat, _) in THEMES.items() if re.search(pat, text, re.I)]


def _kind(tweet: dict[str, Any]) -> str:
    if tweet.get("replying_to") or tweet.get("replying_to_status"):
        return "reply"
    if tweet.get("quote") or tweet.get("quoted_tweet"):
        return "quote"
    if tweet.get("reposted_tweet") or tweet.get("retweeted_tweet"):
        return "repost"
    text = (tweet.get("text") or "").strip()
    if LOW_SIGNAL.match(text):
        return "ack"
    return "original"


def _profile() -> dict[str, Any]:
    out: dict[str, Any] = {"ok": False}
    try:
        with _client() as client:
            resp = client.get(FX_USER)
            resp.raise_for_status()
            user = (resp.json() or {}).get("user") or {}
        if user:
            out = {
                "ok": True,
                "source": "FixTweet",
                "handle": user.get("screen_name") or "elonmusk",
                "name": user.get("name") or "Elon Musk",
                "bio": user.get("description") or "",
                "followers": user.get("followers"),
                "following": user.get("following"),
                "likes": user.get("likes"),
                "url": "https://x.com/elonmusk",
            }
            return out
    except Exception as exc:
        out["error"] = f"fxtwitter: {exc}"
    try:
        with _client() as client:
            resp = client.get(
                GQL_USER,
                params={
                    "variables": json.dumps({"screen_name": "elonmusk", "withSafetyModeUserFields": True}),
                    "features": "{}",
                },
                headers={"Authorization": f"Bearer {BEARER}", "x-twitter-active-user": "yes"},
            )
            resp.raise_for_status()
            legacy = (((resp.json() or {}).get("data") or {}).get("user") or {}).get("result") or {}
            leg = legacy.get("legacy") or {}
        out.update(
            {
                "ok": True,
                "source": "X GraphQL UserByScreenName",
                "handle": leg.get("screen_name") or "elonmusk",
                "name": leg.get("name") or "Elon Musk",
                "bio": leg.get("description") or "",
                "followers": leg.get("followers_count"),
                "following": leg.get("friends_count"),
                "likes": leg.get("favourites_count"),
                "statuses": leg.get("statuses_count"),
                "url": "https://x.com/elonmusk",
            }
        )
        out.pop("error", None)
    except Exception as exc:
        out["error"] = (out.get("error") or "") + f"; gql: {exc}"
    return out


def _status_ids_from_html(html: str, days: int = 18) -> list[str]:
    ids = set(re.findall(r"(20[89]\d{16})", html))
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    keep = []
    for sid in ids:
        try:
            when = datetime.fromtimestamp(_snow_ms(sid) / 1000.0, tz=timezone.utc)
        except Exception:
            continue
        if when >= cutoff:
            keep.append(sid)
    return sorted(keep, key=lambda s: int(s), reverse=True)[:40]


def _fetch_status(client: httpx.Client, sid: str) -> dict[str, Any] | None:
    try:
        resp = client.get(FX_STATUS.format(id=sid))
        if resp.status_code != 200:
            return None
        tweet = (resp.json() or {}).get("tweet")
        if not isinstance(tweet, dict):
            return None
        author = (tweet.get("author") or {}).get("screen_name") or ""
        if author.lower() != "elonmusk":
            return None
        return tweet
    except Exception:
        return None


def _normalize(tweet: dict[str, Any]) -> dict[str, Any]:
    text = (tweet.get("text") or "").strip()
    quote = tweet.get("quote") if isinstance(tweet.get("quote"), dict) else {}
    q_handle = ((quote.get("author") or {}).get("screen_name")) if quote else None
    q_text = (quote.get("text") or "").strip() if quote else ""
    blob = f"{text} {q_text} {q_handle or ''}"
    themes = _themes(blob)
    mentions = [m for m in MENTION.findall(text) if m.lower() != "elonmusk"]
    if q_handle and q_handle.lower() != "elonmusk":
        mentions.append(q_handle)
    kind = _kind(tweet)
    ts = tweet.get("created_timestamp") or 0
    relevant = bool(set(themes) & INVEST) or bool(PROMISE.search(text))
    if kind == "ack" and not themes:
        relevant = False
    return {
        "id": str(tweet.get("id") or tweet.get("id_str") or ""),
        "created_at": _iso(ts) if ts else utcnow(),
        "kind": kind,
        "text": text,
        "text_zh": translate_zh(text[:400]) if text and not LOW_SIGNAL.match(text) else text,
        "url": f"https://x.com/elonmusk/status/{tweet.get('id')}",
        "likes": tweet.get("likes"),
        "replies": tweet.get("replies"),
        "reposts": tweet.get("retweets"),
        "views": tweet.get("views"),
        "quote_handle": q_handle,
        "quote_text": q_text,
        "quote_text_zh": translate_zh(q_text[:280]) if q_text else "",
        "themes": themes,
        "mentions": list(dict.fromkeys(mentions)),
        "relevant": relevant,
        "promise": bool(PROMISE.search(text)),
    }


def _save_posts(rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    now = utcnow()
    with get_db() as db:
        for r in rows:
            db.execute(
                """
                INSERT INTO musk_posts(id, created_at, kind, text, text_zh, url, likes, views,
                    replies, reposts, quote_handle, quote_text, themes, mentions, relevant, promise, fetched_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET
                    likes=excluded.likes, views=excluded.views, replies=excluded.replies,
                    reposts=excluded.reposts, text_zh=excluded.text_zh,
                    themes=excluded.themes, mentions=excluded.mentions,
                    relevant=excluded.relevant, promise=excluded.promise,
                    fetched_at=excluded.fetched_at
                """,
                (
                    r["id"],
                    r["created_at"],
                    r["kind"],
                    r["text"],
                    r.get("text_zh"),
                    r["url"],
                    r.get("likes"),
                    r.get("views"),
                    r.get("replies"),
                    r.get("reposts"),
                    r.get("quote_handle"),
                    r.get("quote_text"),
                    json.dumps(r.get("themes") or [], ensure_ascii=False),
                    json.dumps(r.get("mentions") or [], ensure_ascii=False),
                    1 if r.get("relevant") else 0,
                    1 if r.get("promise") else 0,
                    now,
                ),
            )


def _load_posts(limit: int = 80) -> list[dict[str, Any]]:
    with get_db() as db:
        rows = db.execute(
            "SELECT * FROM musk_posts ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    out = []
    for r in rows:
        item = dict(r)
        item["themes"] = json.loads(item.get("themes") or "[]")
        item["mentions"] = json.loads(item.get("mentions") or "[]")
        item["relevant"] = bool(item.get("relevant"))
        item["promise"] = bool(item.get("promise"))
        out.append(item)
    return out


def _save_profile_snap(profile: dict[str, Any]) -> None:
    if not profile.get("ok"):
        return
    with get_db() as db:
        last = db.execute("SELECT following, followers FROM musk_profile_snap ORDER BY id DESC LIMIT 1").fetchone()
        following, followers = profile.get("following"), profile.get("followers")
        if last and last["following"] == following and last["followers"] == followers:
            return
        db.execute(
            "INSERT INTO musk_profile_snap(taken_at, followers, following, likes, statuses) VALUES(?,?,?,?,?)",
            (utcnow(), followers, following, profile.get("likes"), profile.get("statuses")),
        )


def _profile_history(n: int = 12) -> list[dict[str, Any]]:
    with get_db() as db:
        rows = db.execute(
            "SELECT taken_at, followers, following, likes FROM musk_profile_snap ORDER BY id DESC LIMIT ?",
            (n,),
        ).fetchall()
    items = [dict(r) for r in rows]
    for i, row in enumerate(items):
        nxt = items[i + 1] if i + 1 < len(items) else None
        if nxt and row.get("following") is not None and nxt.get("following") is not None:
            row["following_delta"] = row["following"] - nxt["following"]
        else:
            row["following_delta"] = None
    return items


def _refresh_live() -> dict[str, Any]:
    errors: list[str] = []
    profile = _profile()
    if not profile.get("ok"):
        errors.append(profile.get("error") or "profile failed")
    html = ""
    try:
        with _client() as client:
            resp = client.get(PROFILE)
            resp.raise_for_status()
            html = resp.text
    except Exception as exc:
        errors.append(f"profile html: {exc}")
    ids = _status_ids_from_html(html) if html else []
    tweets: list[dict[str, Any]] = []
    if ids:
        with _client() as client:
            for sid in ids:
                tw = _fetch_status(client, sid)
                if tw:
                    tweets.append(_normalize(tw))
                time.sleep(0.05)
    _save_posts(tweets)
    _save_profile_snap(profile)
    return {"fetched": len(tweets), "ids_seen": len(ids), "errors": errors, "profile": profile}


def _theme_counts(posts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    c: Counter[str] = Counter()
    for p in posts:
        for t in p.get("themes") or []:
            c[t] += 1
    return [
        {"id": k, "label": THEMES[k][1], "count": n, "invest": k in INVEST}
        for k, n in c.most_common()
    ]


def _cadence(posts: list[dict[str, Any]], days: int = 14) -> list[dict[str, Any]]:
    today = datetime.now(timezone.utc).date()
    counts: dict[str, int] = {}
    for p in posts:
        day = (p.get("created_at") or "")[:10]
        if day:
            counts[day] = counts.get(day, 0) + 1
    out = []
    for i in range(days - 1, -1, -1):
        d = (today - timedelta(days=i)).isoformat()
        out.append({"date": d, "count": counts.get(d, 0)})
    return out


def _mentions(posts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    c: Counter[str] = Counter()
    for p in posts:
        for h in p.get("mentions") or []:
            c[h] += 1
    return [{"handle": h, "count": n, "url": f"https://x.com/{h}"} for h, n in c.most_common(12)]


def fetch_musk_x(force: bool = False) -> dict[str, Any]:
    cached = flow_get("musk_x")
    if cached and not force:
        try:
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(cached[1])).total_seconds()
            if age < TTL_SEC:
                return cached[0]
        except Exception:
            pass
    live = _refresh_live()
    posts = _load_posts(80)
    profile = live.get("profile") or {}
    hist = _profile_history()
    delta = hist[0].get("following_delta") if hist else None
    last_follow_change = next((h for h in hist if h.get("following_delta")), None)
    payload = {
        "as_of": utcnow(),
        "ok": bool(posts) or bool(profile.get("ok")),
        "profile": profile,
        "following_delta": delta,
        "following_history": hist,
        "last_follow_change": last_follow_change,
        "posts": posts,
        "themes": _theme_counts(posts),
        "cadence": _cadence(posts),
        "mentions": _mentions(posts),
        "stats": {
            "n": len(posts),
            "relevant": sum(1 for p in posts if p.get("relevant")),
            "promises": sum(1 for p in posts if p.get("promise")),
            "originals": sum(1 for p in posts if p.get("kind") == "original"),
            "quotes": sum(1 for p in posts if p.get("kind") == "quote"),
            "replies": sum(1 for p in posts if p.get("kind") == "reply"),
            "acks": sum(1 for p in posts if p.get("kind") == "ack"),
        },
        "fetched": live.get("fetched"),
        "errors": live.get("errors") or [],
        "note": "未登录的 x.com 只露出主页上最近几条，再用 FixTweet 补全文。本地会把抓到的帖存下来，多刷几次会变长。关注/取关的具体账号 X 不公开，只能快照关注数。点赞和 Spaces 同样没有名单。",
        "watch": [
            {"name": "Elon 主页", "url": "https://x.com/elonmusk", "why": "一手原文。先看原创和引用，单字回复可以扫过。"},
            {"name": "他在关注谁", "url": "https://x.com/elonmusk/following", "why": "必须自己打开看。接口不给关注列表。"},
            {"name": "搜索 Elon followed", "url": "https://x.com/search?q=%22elon%20followed%22%20OR%20%22Elon%20unfollowed%22&f=live", "why": "第三方会截图转发关注变动，比官方接口快，但要交叉核实。"},
            {"name": "Tesla 官方", "url": "https://x.com/tesla", "why": "公司口径，对照他本人有没有抢跑。"},
            {"name": "SpaceX 官方", "url": "https://x.com/SpaceX", "why": "发射窗口以官方为准，他本人常只回一个 Yes。"},
            {"name": "xAI", "url": "https://x.com/xai", "why": "Grok / 算力叙事。"},
        ],
        "advice": [
            "投资相关只看带 Tesla / FSD / Robotaxi / SpaceX / 星链 / Grok 标签的。政治和单字回复（Yes / Indeed）对定价几乎没信息。",
            "引用比原创更常见。真正的增量往往在他转发的那条里，所以引用原文也留在卡片上。",
            "出现 will / next month / 年底 这类句子，当成叙事进台账，不要当成时间表。",
            "关注数若突然 ±10 以上，打开 following 页看新增是工程师、政客还是模因号。",
            "不要追秒级。8 分钟缓存足够；他深夜连发时，看主题分布比看每一条回「Yeah」更有用。",
        ],
        "source": "x.com 未登录主页 + FixTweet",
    }
    flow_set("musk_x", payload)
    return payload
