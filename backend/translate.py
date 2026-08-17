from __future__ import annotations

import json
import re
from typing import Any

import httpx

from db import flow_get, flow_set

_CJK = re.compile(r"[\u4e00-\u9fff]")


def _mostly_cjk(text: str) -> bool:
    if not text:
        return True
    cjk = len(_CJK.findall(text))
    return cjk >= max(4, len(text) * 0.3)


def translate_zh(text: str) -> str:
    text = (text or "").strip()
    if not text or _mostly_cjk(text):
        return text
    key = "tr:" + text[:180]
    cached = flow_get("translate")
    bag: dict[str, Any] = cached[0] if cached else {}
    if key in bag:
        return str(bag[key])
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(
                "https://translate.googleapis.com/translate_a/single",
                params={"client": "gtx", "sl": "auto", "tl": "zh-CN", "dt": "t", "q": text[:800]},
            )
            resp.raise_for_status()
            data = resp.json()
        out = "".join(part[0] for part in (data[0] or []) if part and part[0])
        out = out.strip() or text
    except Exception:
        return text
    bag[key] = out
    # keep bag from growing without bound
    if len(bag) > 800:
        bag = dict(list(bag.items())[-400:])
    try:
        flow_set("translate", bag)
    except Exception:
        pass
    return out
