from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

import httpx

from db import flow_get, flow_set
from flows import _age_sec
from ops_series import charts_payload, grok_payload

OPS_TTL_SEC = 30 * 60
STARLINK_TTL_SEC = 12 * 3600
UA = "musk-board/0.1 (personal research dashboard)"

LL = "https://ll.thespacedevs.com/2.2.0"
MCDOWELL = "https://planet4589.org/space/con/star/stats.html"
# Last successful Launch Library pull this session (2026-08-17). Used only if live + cache miss.
LAST_LL = {"ytd": 226, "ytd_success": 99, "as_of": "2026-08-17"}


def _client() -> httpx.Client:
    return httpx.Client(timeout=18.0, headers={"User-Agent": UA}, follow_redirects=True)


def fetch_ops(force: bool = False) -> dict[str, Any]:
    cached = flow_get("ops")
    if cached and not force and _age_sec(cached[1]) < OPS_TTL_SEC:
        return cached[0]
    launches = _launches(force=force)
    starlink = _starlink(force=force)
    payload = {
        "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "launches": launches,
        "starlink": starlink,
        "robotaxi": _robotaxi_card(),
        "tesla_ops": _tesla_ops(force=force),
        "software": _software(force=force),
        "nhtsa": _nhtsa(force=force),
        "grok": grok_payload(),
        "charts": charts_payload(launches.get("by_year") or {}),
        "watch": WATCH,
        "extras": EXTRAS,
    }
    flow_set("ops", payload)
    return payload


def _ll_get(path: str, params: dict[str, Any]) -> dict[str, Any]:
    with _client() as client:
        resp = client.get(f"{LL}{path}", params=params)
        resp.raise_for_status()
        data = resp.json()
    return data if isinstance(data, dict) else {}


def _launches(force: bool = False) -> dict[str, Any]:
    year = datetime.now(timezone.utc).year
    errors: list[str] = []
    upcoming: list[dict[str, Any]] = []
    recent: list[dict[str, Any]] = []
    ytd = ytd_success = None
    try:
        data = _ll_get("/launch/upcoming/", {"lsp__name": "SpaceX", "limit": 8, "mode": "list"})
        upcoming = [_launch_row(x) for x in (data.get("results") or [])]
    except Exception as exc:
        errors.append(f"upcoming: {exc}")
    try:
        data = _ll_get("/launch/", {"lsp__name": "SpaceX", "net__gte": f"{year}-01-01", "limit": 1, "mode": "list"})
        ytd = data.get("count")
    except Exception as exc:
        errors.append(f"ytd: {exc}")
    try:
        data = _ll_get(
            "/launch/",
            {"lsp__name": "SpaceX", "net__gte": f"{year}-01-01", "status": 3, "limit": 1, "mode": "list"},
        )
        ytd_success = data.get("count")
    except Exception as exc:
        errors.append(f"success: {exc}")
    monthly: list[dict[str, Any]] = []
    by_year: dict[int, dict[int, int]] = {}
    try:
        data = _ll_get("/launch/previous/", {"lsp__name": "SpaceX", "limit": 8, "mode": "list"})
        rows = [_launch_row(x) for x in (data.get("results") or [])]
        recent = rows[:6]
        monthly = _bucket_monthly(rows)
    except Exception as exc:
        errors.append(f"previous: {exc}")
    # Monthly YoY series uses verified fallback in ops_series; only overlay
    # a year if we already cached a complete pagination from a previous run.
    for hist_year in (2024, 2025, year):
        cached_year = flow_get(f"ll_year_{hist_year}")
        if cached_year:
            rows = list(cached_year[0].get("rows") or [])
            if rows:
                by_year[hist_year] = _bucket_months(rows)
    prev_card = flow_get("launches_card")
    if errors and prev_card:
        old = prev_card[0]
        if ytd is None:
            ytd = old.get("ytd")
        if ytd_success is None:
            ytd_success = old.get("ytd_success")
        if not upcoming:
            upcoming = old.get("upcoming") or []
        if not recent:
            recent = old.get("recent") or []
            monthly = old.get("monthly") or monthly
    if ytd is None:
        ytd = LAST_LL["ytd"]
        errors.append(f"ytd: using last LL observation {LAST_LL['as_of']}")
    if ytd_success is None:
        ytd_success = LAST_LL["ytd_success"]
        errors.append(f"success: using last LL observation {LAST_LL['as_of']}")
    starship = [
        x
        for x in upcoming + recent
        if "starship" in (x.get("rocket") or "").lower() or "starship" in (x.get("name") or "").lower()
    ]
    payload = {
        "ok": bool(upcoming or recent or ytd is not None),
        "source": "The Space Devs Launch Library 2",
        "source_url": "https://thespacedevs.com/llapi",
        "kind": "fact",
        "ytd": ytd,
        "ytd_success": ytd_success,
        "upcoming": upcoming,
        "recent": recent,
        "starship": starship[:3],
        "monthly": monthly,
        "by_year": by_year,
        "note": "行业公共发射库。窗口会变，以 T-0 当天为准。",
        "error": "; ".join(errors) if errors else None,
    }
    if payload["ok"]:
        flow_set("launches_card", {k: v for k, v in payload.items() if k != "by_year"})
    return payload


def _ll_year_rows(hist_year: int, force: bool = False) -> tuple[list[dict[str, Any]], str | None]:
    """Paginate Launch Library (max 100/page) and cache completed years."""
    key = f"ll_year_{hist_year}"
    now_year = datetime.now(timezone.utc).year
    ttl = OPS_TTL_SEC if hist_year == now_year else 7 * 24 * 3600
    cached = flow_get(key)
    if cached and not force and _age_sec(cached[1]) < ttl:
        raw = cached[0].get("rows") or []
        return list(raw), None
    try:
        rows: list[dict[str, Any]] = []
        offset = 0
        page = 100
        total = None
        while offset < 500:
            data = _ll_get(
                "/launch/previous/",
                {
                    "lsp__name": "SpaceX",
                    "net__gte": f"{hist_year}-01-01",
                    "net__lt": f"{hist_year + 1}-01-01",
                    "limit": page,
                    "offset": offset,
                    "mode": "list",
                },
            )
            batch = [_launch_row(x) for x in (data.get("results") or [])]
            rows.extend(batch)
            total = data.get("count")
            offset += len(batch)
            if not batch or (total is not None and offset >= total) or not data.get("next"):
                break
        warn = None
        if total is not None and len(rows) < total:
            warn = f"year{hist_year}: got {len(rows)}/{total}"
        flow_set(key, {"rows": rows, "count": total if total is not None else len(rows)})
        return rows, warn
    except Exception as exc:
        if cached:
            return list(cached[0].get("rows") or []), f"year{hist_year}: {exc} (using cache)"
        raise


def _bucket_months(rows: list[dict[str, Any]]) -> dict[int, int]:
    counts: dict[int, int] = {}
    for row in rows:
        net = row.get("net") or ""
        if len(net) < 7:
            continue
        try:
            month = int(net[5:7])
        except ValueError:
            continue
        counts[month] = counts.get(month, 0) + 1
    return counts


def _bucket_monthly(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    counts = _bucket_months(rows)
    return [{"time": f"2000-{m:02d}-01", "value": n, "label": f"{m}月"} for m, n in sorted(counts.items())]


def _launch_row(item: dict[str, Any]) -> dict[str, Any]:
    rocket_obj = item.get("rocket")
    rocket = ""
    if isinstance(rocket_obj, dict):
        rocket = ((rocket_obj.get("configuration") or {}).get("full_name")) or ""
    pad_obj = item.get("pad")
    if isinstance(pad_obj, dict):
        pad = pad_obj.get("name") or ""
        loc = ((pad_obj.get("location") or {}).get("name")) or ""
    else:
        pad = str(pad_obj or "")
        loc = str(item.get("location") or "")
    status_obj = item.get("status")
    if isinstance(status_obj, dict):
        status = status_obj.get("abbrev") or status_obj.get("name") or ""
    else:
        status = str(status_obj or "")
    name = item.get("name") or ""
    if not rocket and "|" in name:
        rocket = name.split("|", 1)[0].strip()
    return {
        "name": name,
        "net": item.get("net") or "",
        "status": status,
        "rocket": rocket,
        "pad": pad,
        "location": loc,
        "url": item.get("url") or "https://thespacedevs.com/",
    }


def _starlink(force: bool = False) -> dict[str, Any]:
    cached = flow_get("starlink")
    if cached and not force and _age_sec(cached[1]) < STARLINK_TTL_SEC:
        return cached[0]
    try:
        with _client() as client:
            resp = client.get(MCDOWELL)
            resp.raise_for_status()
        html = resp.text
        block = re.search(r"Total Star.*?<TR><TD>Total</TD>(.*?)</TR>", html, re.I | re.S)
        if not block:
            raise ValueError("未解析到 Total 行")
        nums = [int(x) for x in re.findall(r">\s*(\d+)\s*</TD>", block.group(1))]
        if len(nums) < 11:
            raise ValueError(f"Total 行字段不足: {nums}")
        payload = {
            "ok": True,
            "source": "Jonathan McDowell Starlink Statistics",
            "source_url": MCDOWELL,
            "kind": "fact",
            "launched": nums[0],
            "failed_to_orbit": nums[1],
            "down": nums[5],
            "in_orbit": nums[6],
            "working": nums[10],
            "note": "航天统计权威来源。工作星 ≠ 全部在轨星。比 CelesTrak 原始星历更适合看星座健康。",
        }
        if len(nums) >= 20:
            payload["drift"] = nums[17]
            payload["ascent"] = nums[18]
            payload["operational"] = nums[19]
        flow_set("starlink", payload)
        return payload
    except Exception as exc:
        payload = {
            "ok": False,
            "error": str(exc),
            "source": "Jonathan McDowell Starlink Statistics",
            "source_url": MCDOWELL,
            "kind": "fact",
        }
        return payload


NATA = "https://www.notateslaapp.com/software-updates/history/"
TESLA_DELIVERY_IR = "https://ir.tesla.com/press-release/tesla-second-quarter-2026-production-deliveries-and-deployments"
TESLA_DELIVERY_MIRROR = "https://electrek.co/2026/07/02/tesla-q2-2026-deliveries-480126/"


def _tesla_ops(force: bool = False) -> dict[str, Any]:
    cached = flow_get("tesla_ops")
    if cached and not force and _age_sec(cached[1]) < STARLINK_TTL_SEC:
        return cached[0]
    official = {
        "ok": True,
        "kind": "fact",
        "period": "2026 Q2",
        "date": "2026-07-02",
        "produced": 451758,
        "delivered": 480126,
        "energy_gwh": 13.5,
        "model3y_delivered": 467762,
        "other_delivered": 12364,
        "yoy_deliveries": "约 +25%",
        "note": "交付多于产量，去库存约 2.8 万辆。储能 13.5 GWh，同比约 +40%。官方稿 Tesla IR 常对脚本 403，数字以公司新闻稿为准，Electrek 作镜像核对。",
        "source": "Tesla IR 交付稿",
        "source_url": TESLA_DELIVERY_IR,
        "mirror_url": TESLA_DELIVERY_MIRROR,
        "confirmed": False,
    }
    try:
        with _client() as client:
            resp = client.get(TESLA_DELIVERY_MIRROR)
            resp.raise_for_status()
        text = resp.text
        if "480,126" in text and "451,758" in text:
            official["confirmed"] = True
            official["note"] += " Electrek 镜像仍能核对到同一组数字。"
    except Exception as exc:
        official["confirm_error"] = str(exc)
    flow_set("tesla_ops", official)
    return official


def _software(force: bool = False) -> dict[str, Any]:
    cached = flow_get("software")
    if cached and not force and _age_sec(cached[1]) < OPS_TTL_SEC:
        return cached[0]
    try:
        with _client() as client:
            resp = client.get(NATA, headers={"User-Agent": "Mozilla/5.0 musk-board/0.1"})
            resp.raise_for_status()
        html = resp.text
        items = []
        for m in re.finditer(
            r'id="(20\d{2}\.\d+)"[\s\S]{0,2500}?href="(https://www.notateslaapp.com/software-updates/version/[^"]+)"[\s\S]{0,800}?<ul class="release-notes"[^>]*>([\s\S]*?)</ul>',
            html,
        ):
            version, url, ul = m.group(1), m.group(2), m.group(3)
            highlights = re.findall(r"<li>(.*?)</li>", ul)
            highlights = [re.sub(r"<[^>]+>", "", h).strip() for h in highlights if h.strip()]
            blob = " ".join(highlights).lower()
            items.append(
                {
                    "version": version,
                    "url": url,
                    "highlights": highlights[:6],
                    "mentions_fsd": any(k in blob for k in ("fsd", "autopilot", "robotaxi", "unsupervised")),
                }
            )
            if len(items) >= 4:
                break
        if not items:
            raise ValueError("未解析到版本")
        payload = {
            "ok": True,
            "kind": "fact",
            "source": "Not a Tesla App",
            "source_url": NATA,
            "latest": items[0]["version"],
            "items": items,
            "note": "这是软件版本发布，不是 Robotaxi 车队渗透。有 FSD 字样会单独标出。",
        }
        flow_set("software", payload)
        return payload
    except Exception as exc:
        return {
            "ok": False,
            "error": str(exc),
            "source": "Not a Tesla App",
            "source_url": NATA,
            "items": [],
        }


def _nhtsa(force: bool = False) -> dict[str, Any]:
    cached = flow_get("nhtsa")
    if cached and not force and _age_sec(cached[1]) < STARLINK_TTL_SEC:
        return cached[0]
    seen: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    queries = [
        (model, year)
        for model in ("model y", "model 3", "cybertruck", "model s")
        for year in (2025, 2026, 2024)
    ]
    try:
        with _client() as client:
            for model, year in queries:
                try:
                    resp = client.get(
                        "https://api.nhtsa.gov/recalls/recallsByVehicle",
                        params={"make": "tesla", "model": model, "modelYear": str(year)},
                    )
                    if resp.status_code != 200:
                        errors.append(f"{model} {year}: HTTP {resp.status_code}")
                        continue
                    try:
                        data = resp.json()
                    except Exception:
                        data = {"results": _nhtsa_regex(resp.text)}
                    for row in data.get("results") or []:
                        cid = row.get("NHTSACampaignNumber")
                        if not cid:
                            continue
                        seen[cid] = {
                            "campaign": cid,
                            "date": _nhtsa_date(row.get("ReportReceivedDate")),
                            "component": row.get("Component") or "",
                            "summary": (row.get("Summary") or "")[:240],
                            "ota": bool(row.get("overTheAirUpdate")),
                            "units": row.get("PotentiallyAffectedNo") or row.get("PotentialNumberofUnitsAffected"),
                            "url": f"https://www.nhtsa.gov/recalls?nhtsaId={cid}",
                        }
                except Exception as exc:
                    errors.append(f"{model} {year}: {exc}")
        items = sorted(seen.values(), key=lambda x: x.get("date") or "", reverse=True)
        payload = {
            "ok": True,
            "kind": "fact",
            "source": "NHTSA recalls API",
            "source_url": "https://www.nhtsa.gov/nhtsa-datasets-and-apis",
            "count": len(items),
            "items": items[:8],
            "note": "合并 Model 3/Y/S 与 Cybertruck、2024–2026 年款后去重。这是召回，不是缺陷调查全表。",
            "errors": errors[:4],
        }
        flow_set("nhtsa", payload)
        return payload
    except Exception as exc:
        return {"ok": False, "error": str(exc), "items": [], "count": 0}


def _nhtsa_regex(text: str) -> list[dict[str, Any]]:
    rows = []
    for block in re.findall(r'\{[^{}]*NHTSACampaignNumber[^{}]*\}', text):
        def g(key):
            m = re.search(rf'"{key}"\s*:\s*"([^"]*)"', block)
            if m:
                return m.group(1)
            m = re.search(rf'"{key}"\s*:\s*(true|false|\d+)', block)
            return m.group(1) if m else None
        rows.append(
            {
                "NHTSACampaignNumber": g("NHTSACampaignNumber"),
                "ReportReceivedDate": g("ReportReceivedDate"),
                "Component": g("Component"),
                "Summary": g("Summary") or "",
                "overTheAirUpdate": g("overTheAirUpdate") == "true",
            }
        )
    return rows


def _nhtsa_date(raw: Any) -> str:
    s = str(raw or "")
    digits = re.sub(r"\D", "", s)
    if len(digits) >= 8:
        digits = digits[:8]
        # NHTSA often uses DDMMYYYY; if day>12 treat as such, else MMDDYYYY.
        if int(digits[:2]) > 12:
            return f"{digits[4:8]}-{digits[2:4]}-{digits[:2]}"
        return f"{digits[4:8]}-{digits[:2]}-{digits[2:4]}"
    return s[:10]


def _robotaxi_card() -> dict[str, Any]:
    return {
        "ok": False,
        "connected": False,
        "kind": "narrative",
        "source": "Robotaxi Tracker + Tesla 季报",
        "note": "Robotaxi Tracker 是目前唯一像样的第三方车队观察站，但接口对服务器关闭（前端才给数据）。看板不编车队数。官方英里数看季报，街上的车看 Tracker。",
        "official": {
            "label": "公司口径（2026 Q2 电话会）",
            "points": [
                "无监督 Robotaxi 累计超过 38 万英里",
                "覆盖两个州、六个城市",
                "管理层称安全记录良好——这是公司口径，需对照第三方事故/追踪",
            ],
            "url": "https://www.notateslaapp.com/news/4486/tesla-robotaxi-hits-380k-unsupervised-miles-names-next-markets",
        },
        "tracker_url": "https://robotaxitracker.com/",
        "methodology_url": "https://robotaxitracker.com/methodology",
        "look_at": ["活跃车辆", "无监督占比", "城市数", "近 7 日活跃率", "等待时间"],
    }


WATCH = [
    {
        "id": "robotaxi",
        "title": "Robotaxi 实际运营",
        "ticker": "TSLA",
        "connected": False,
        "why": "验证无人监管是不是真在扩，而不是演示。",
        "look_at": ["无监督车辆/行程占比", "城市数", "周活跃率"],
        "sources": [
            {"name": "Robotaxi Tracker", "kind": "web", "url": "https://robotaxitracker.com/", "note": "第三方车队观察，优先看。"},
            {"name": "Tesla IR / 季报", "kind": "web", "url": "https://ir.tesla.com/", "note": "官方英里数和城市口径。"},
            {"name": "Not a Tesla App", "kind": "web", "url": "https://www.notateslaapp.com/", "note": "软件版本与 Robotaxi 纪要。"},
            {"name": "Sawyer Merritt", "kind": "x", "url": "https://x.com/SawyerMerritt", "handle": "@SawyerMerritt"},
        ],
    },
    {
        "id": "starship-pad",
        "title": "Starship / 工位准备",
        "ticker": "SPCX",
        "connected": False,
        "why": "发射库给窗口，不给储罐、塔吊、船体焊接。准备情况仍靠现场。",
        "look_at": ["下次试飞窗口", "船体/塔架进展", "FAA 许可"],
        "sources": [
            {"name": "NASASpaceflight", "kind": "web", "url": "https://www.nasaspaceflight.com/", "note": "现场与进度。"},
            {"name": "NASASpaceflight", "kind": "x", "url": "https://x.com/NASASpaceflight", "handle": "@NASASpaceflight"},
            {"name": "NASASpaceflight YouTube", "kind": "youtube", "url": "https://www.youtube.com/@NASASpaceflight"},
            {"name": "Everyday Astronaut", "kind": "youtube", "url": "https://www.youtube.com/@EverydayAstronaut"},
            {"name": "Marcus House", "kind": "youtube", "url": "https://www.youtube.com/@MarcusHouse"},
            {"name": "LabPadre", "kind": "web", "url": "https://www.labpadre.com/", "note": "Starbase 摄像头。"},
            {"name": "FAA 商业航天许可", "kind": "web", "url": "https://www.faa.gov/space/licenses", "note": "Starship 许可与环境文件。"},
            {"name": "SpaceX Updates", "kind": "web", "url": "https://www.spacex.com/updates"},
        ],
    },
    {
        "id": "terafab",
        "title": "Terafab 建设",
        "ticker": "TSLA / SPCX / INTC",
        "connected": False,
        "why": "没有进度百分比。只适合记里程碑：选址、许可、动土、厂房、设备、试产。",
        "look_at": ["Grimes County 许可", "Intel 是否仍在项目里", "资本开支披露"],
        "sources": [
            {"name": "Reuters 168 亿首期（2026-08-06）", "kind": "web", "url": "https://www.reuters.com/business/media-telecom/spacex-says-terafab-be-built-texas-with-initial-investment-168-billion-2026-08-06/"},
            {"name": "TechCrunch 选址德州", "kind": "web", "url": "https://techcrunch.com/2026/08/06/tesla-and-spacex-will-invest-16-8b-to-start-building-terafab-chip-factory-in-texas/"},
            {"name": "Wikipedia Terafab", "kind": "web", "url": "https://en.wikipedia.org/wiki/Terafab", "note": "时间线索引，需回点一手。"},
            {"name": "Tesla IR", "kind": "web", "url": "https://ir.tesla.com/"},
            {"name": "Intel 新闻", "kind": "web", "url": "https://www.intel.com/content/www/us/en/newsroom/home.html"},
            {"name": "Grimes County", "kind": "web", "url": "https://www.co.grimes.tx.us/", "note": "地方许可与听证。"},
        ],
    },
]

EXTRAS = [
    {
        "id": "delivery-estimates",
        "title": "下季度交付跟踪（估算）",
        "ticker": "TSLA",
        "why": "官方数字按季出。季度中间看估算，不把它当事实。",
        "sources": [
            {"name": "Troy Teslike", "kind": "x", "url": "https://x.com/TroyTeslike", "handle": "@TroyTeslike"},
            {"name": "Tesla IR 下一次交付稿", "kind": "web", "url": "https://ir.tesla.com/"},
        ],
    },
    {
        "id": "fsd-miles",
        "title": "FSD 车主里程 / 实测",
        "ticker": "TSLA",
        "why": "版本已接入。渗透率和干预率仍靠车主样本。",
        "sources": [
            {"name": "Teslascope", "kind": "web", "url": "https://teslascope.com/"},
            {"name": "Whole Mars Catalog", "kind": "x", "url": "https://x.com/WholeMarsBlog", "handle": "@WholeMarsBlog"},
        ],
    },
    {
        "id": "nhtsa-odi",
        "title": "NHTSA 缺陷调查（ODI）",
        "ticker": "TSLA",
        "why": "召回已接入。正式调查案卷仍要去 ODI 页面翻。",
        "sources": [
            {"name": "NHTSA 召回/调查搜索", "kind": "web", "url": "https://www.nhtsa.gov/recalls"},
            {"name": "Sawyer Merritt", "kind": "x", "url": "https://x.com/SawyerMerritt", "handle": "@SawyerMerritt"},
        ],
    },
    {
        "id": "china-wholesale",
        "title": "中国批发 / 出口",
        "ticker": "TSLA",
        "why": "上海仍是销量和利润的短期体温计。",
        "sources": [
            {"name": "乘联会", "kind": "web", "url": "http://www.cpcaauto.com/"},
            {"name": "Teslaconomics", "kind": "x", "url": "https://x.com/Teslaconomics", "handle": "@Teslaconomics"},
        ],
    },
    {
        "id": "starlink-subs",
        "title": "Starlink 用户与 ARPU",
        "ticker": "SPCX",
        "why": "在轨星能接，用户数接不到。现金引擎要看财报拆分。",
        "sources": [
            {"name": "SpaceX 财报 / IR", "kind": "web", "url": "https://www.spacex.com/updates"},
            {"name": "Michael Sheetz", "kind": "x", "url": "https://x.com/thesheetztweetz", "handle": "@thesheetztweetz"},
        ],
    },
    {
        "id": "colossus",
        "title": "Colossus / 地面超算与电力",
        "ticker": "SPCX / CEG",
        "why": "轨道算力是远期，真在烧钱的是孟菲斯等地的电和 GPU。",
        "sources": [
            {"name": "xAI", "kind": "web", "url": "https://x.ai/"},
            {"name": "xAI", "kind": "x", "url": "https://x.com/xai", "handle": "@xai"},
            {"name": "孟菲斯本地新闻检索", "kind": "web", "url": "https://www.google.com/search?q=xAI+Colossus+Memphis+power"},
        ],
    },
    {
        "id": "optimus-factory",
        "title": "Optimus 工厂部署",
        "ticker": "TSLA",
        "why": "没有第三方产量跟踪。只信工厂内部部署数字和供应商订单。",
        "sources": [
            {"name": "Tesla AI 日 / 季报", "kind": "web", "url": "https://www.tesla.com/AI"},
            {"name": "Farzad", "kind": "youtube", "url": "https://www.youtube.com/@farzad"},
        ],
    },
    {
        "id": "neuralink",
        "title": "Neuralink 临床试验",
        "ticker": "观察",
        "why": "不交易，但出事后会冲击整个 Musk 溢价。",
        "sources": [
            {"name": "Neuralink", "kind": "web", "url": "https://neuralink.com/"},
            {"name": "Neuralink", "kind": "x", "url": "https://x.com/neuralink", "handle": "@neuralink"},
        ],
    },
    {
        "id": "faa-starship",
        "title": "FAA / 环保对 Starship 的约束",
        "ticker": "SPCX",
        "why": "工程以外，许可是最大的节奏开关。",
        "sources": [
            {"name": "FAA Boca Chica / Starship", "kind": "web", "url": "https://www.faa.gov/space/stakeholder_engagement/spacex_starship"},
            {"name": "FAA 商业航天许可", "kind": "web", "url": "https://www.faa.gov/space/licenses"},
            {"name": "Eric Berger", "kind": "x", "url": "https://x.com/SciGuySpace", "handle": "@SciGuySpace"},
        ],
    },
]
