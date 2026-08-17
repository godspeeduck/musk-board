from __future__ import annotations

from pathlib import Path

APP_NAME = "马斯克看板"
APP_VERSION = "0.1.0"

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path.home() / ".musk-board"
DB_PATH = DATA_DIR / "musk.db"

QUOTE_TTL_SEC = 180
HISTORY_TTL_SEC = 6 * 3600
NEWS_TTL_SEC = 20 * 60
PERP_TTL_SEC = 120
ARK_TTL_SEC = 6 * 3600
HOLDERS_TTL_SEC = 6 * 3600

BENCHMARK = "^NDX"
BENCHMARK_NAME = "纳斯达克100"
QQQ = "QQQ"
ARKK = "ARKK"

# 核心与传导层。Yahoo 代码与展示代码分开。
INSTRUMENTS = [
    {
        "id": "TSLA",
        "yahoo": "TSLA",
        "name": "Tesla",
        "name_zh": "特斯拉",
        "tier": "core",
        "kind": "public",
        "market": "US",
        "theme": ["fsd", "optimus", "energy"],
        "horizon": "core",
        "transmission": "主线。短线日交易、中线波段、长线持仓都会做。",
    },
    {
        "id": "SPCX",
        "yahoo": "SPCX",
        "name": "SpaceX",
        "name_zh": "太空探索",
        "tier": "core",
        "kind": "public",
        "market": "US",
        "theme": ["starlink", "starship", "space_compute"],
        "horizon": "core",
        "transmission": "主线。短线日交易、中线波段、长线持仓都会做。",
    },
    {
        "id": "NVDA",
        "yahoo": "NVDA",
        "name": "NVIDIA",
        "name_zh": "英伟达",
        "tier": "spend",
        "kind": "public",
        "market": "US",
        "theme": ["space_compute", "fsd"],
        "horizon": "satellite",
        "transmission": "卫星层。Tesla/xAI 算力开支的直接受益方；只在主线叙事或订单变化时做短中线。",
    },
    {
        "id": "TSM",
        "yahoo": "TSM",
        "name": "TSMC",
        "name_zh": "台积电",
        "tier": "spend",
        "kind": "public",
        "market": "US",
        "theme": ["fsd", "space_compute"],
        "horizon": "satellite",
        "transmission": "卫星层。芯片代工；只在自研芯片/放量叙事启动时做短中线。",
    },
    {
        "id": "6752.T",
        "yahoo": "6752.T",
        "name": "Panasonic",
        "name_zh": "松下",
        "tier": "spend",
        "kind": "public",
        "market": "JP",
        "theme": ["energy"],
        "horizon": "satellite",
        "transmission": "卫星层。Tesla 圆柱电芯长期供应商；交付/储能订单变化时做短中线。",
    },
    {
        "id": "373220.KS",
        "yahoo": "373220.KS",
        "name": "LG Energy Solution",
        "name_zh": "LG新能源",
        "tier": "spend",
        "kind": "public",
        "market": "KR",
        "theme": ["energy"],
        "horizon": "satellite",
        "transmission": "卫星层。Tesla 电芯供应之一；销量或储能放量时做短中线。",
    },
    {
        "id": "300750.SZ",
        "yahoo": "300750.SZ",
        "name": "CATL",
        "name_zh": "宁德时代",
        "tier": "spend",
        "kind": "public",
        "market": "CN",
        "theme": ["energy"],
        "horizon": "satellite",
        "transmission": "卫星层。中国产车与 Megapack 的 LFP 来源之一。",
    },
    {
        "id": "006400.KS",
        "yahoo": "006400.KS",
        "name": "Samsung SDI",
        "name_zh": "三星SDI",
        "tier": "spend",
        "kind": "public",
        "market": "KR",
        "theme": ["energy"],
        "horizon": "satellite",
        "transmission": "卫星层。储能电芯订单受益方，不是整车默认供应商。",
    },
    {
        "id": "005930.KS",
        "yahoo": "005930.KS",
        "name": "Samsung Electronics",
        "name_zh": "三星电子",
        "tier": "infra",
        "kind": "public",
        "market": "KR",
        "theme": ["fsd", "space_compute"],
        "horizon": "satellite",
        "transmission": "卫星层。芯片/存储合作；体量大，弹性小于纯电池或执行器股。",
    },
    {
        "id": "INTC",
        "yahoo": "INTC",
        "name": "Intel",
        "name_zh": "英特尔",
        "tier": "infra",
        "kind": "public",
        "market": "US",
        "theme": ["space_compute"],
        "horizon": "satellite",
        "transmission": "卫星层。Terafab 合作方。纯事件驱动。",
    },
    {
        "id": "RKLB",
        "yahoo": "RKLB",
        "name": "Rocket Lab",
        "name_zh": "火箭实验室",
        "tier": "infra",
        "kind": "public",
        "market": "US",
        "theme": ["starship"],
        "horizon": "satellite",
        "transmission": "卫星层。发射对照股，不是供应商。空间板块 Beta。",
    },
    {
        "id": "CEG",
        "yahoo": "CEG",
        "name": "Constellation Energy",
        "name_zh": "星座能源",
        "tier": "infra",
        "kind": "public",
        "market": "US",
        "theme": ["space_compute"],
        "horizon": "satellite",
        "transmission": "卫星层。美国电力/核电，地面超算用电代理。",
    },
    {
        "id": "NEURALINK",
        "yahoo": None,
        "name": "Neuralink",
        "name_zh": "神经连接",
        "tier": "private",
        "kind": "private",
        "market": "PRIVATE",
        "theme": [],
        "horizon": "watch",
        "transmission": "私人公司。只跟踪临床试验与融资估值，不假装有股价。",
    },
    {
        "id": "BORING",
        "yahoo": None,
        "name": "The Boring Company",
        "name_zh": "无聊公司",
        "tier": "private",
        "kind": "private",
        "market": "PRIVATE",
        "theme": [],
        "horizon": "watch",
        "transmission": "私人公司。隧道项目与城市许可是主观察点。",
    },
    {
        "id": "002050.SZ",
        "yahoo": "002050.SZ",
        "name": "Sanhua Intelligent Controls",
        "name_zh": "三花智控",
        "tier": "satellite",
        "kind": "public",
        "market": "CN",
        "theme": ["optimus"],
        "horizon": "satellite",
        "transmission": "Optimus 直线执行器总成。公开报道的核心上游，只在人形机器人订单/产能新闻时做短中线。",
    },
    {
        "id": "601689.SS",
        "yahoo": "601689.SS",
        "name": "Tuopu Group",
        "name_zh": "拓普集团",
        "tier": "satellite",
        "kind": "public",
        "market": "CN",
        "theme": ["optimus"],
        "horizon": "satellite",
        "transmission": "Optimus 旋转/直线执行器组装。Tesla 老供应商延伸到人形，事件驱动。",
    },
    {
        "id": "688017.SS",
        "yahoo": "688017.SS",
        "name": "Green Harmonic",
        "name_zh": "绿的谐波",
        "tier": "satellite",
        "kind": "public",
        "market": "CN",
        "theme": ["optimus"],
        "horizon": "satellite",
        "transmission": "谐波减速器。Optimus 关节关键件，弹性大、确定性低于三花/拓普。",
    },
    {
        "id": "6594.T",
        "yahoo": "6594.T",
        "name": "Nidec",
        "name_zh": "日本电产",
        "tier": "satellite",
        "kind": "public",
        "market": "JP",
        "theme": ["optimus"],
        "horizon": "satellite",
        "transmission": "精密电机/执行器。体量大，Optimus 弹性小于 A 股专供名字。",
    },
]

TIER_LABEL = {
    "core": "核心 · 主线",
    "spend": "直接花钱 · 卫星",
    "infra": "基建/对照 · 卫星",
    "private": "私人公司",
    "satellite": "上游专供 · 卫星",
}

HORIZON_LABEL = {
    "core": "短 / 中 / 长都做",
    "satellite": "短中线 · 叙事或基本面触发",
    "watch": "只跟踪，不交易",
}

INST_BY_ID = {i["id"]: i for i in INSTRUMENTS}


def inst_of(symbol: str) -> dict | None:
    return INST_BY_ID.get(symbol)


def display_name(symbol: str) -> str:
    inst = INST_BY_ID.get(symbol)
    if not inst:
        return symbol
    return f"{inst['name_zh']} {symbol}"


def enrich_symbols(symbols: list[str], roles: dict[str, str] | None = None) -> list[dict]:
    out = []
    roles = roles or {}
    for symbol in symbols:
        inst = INST_BY_ID.get(symbol, {})
        out.append(
            {
                "id": symbol,
                "name_zh": inst.get("name_zh") or symbol,
                "name": inst.get("name") or symbol,
                "label": display_name(symbol),
                "role": roles.get(symbol, ""),
                "horizon": inst.get("horizon") or "satellite",
            }
        )
    return out

ACCOUNTS = [
    {"handle": "elonmusk", "name": "Elon Musk", "tier": "primary", "note": "一手。每条进分类器。"},
    {"handle": "tesla", "name": "Tesla", "tier": "primary", "note": "官方。"},
    {"handle": "SpaceX", "name": "SpaceX", "tier": "primary", "note": "官方。"},
    {"handle": "xai", "name": "xAI", "tier": "primary", "note": "现为 SpaceX AI 分部官方。"},
    {"handle": "Starlink", "name": "Starlink", "tier": "primary", "note": "官方。"},
    {"handle": "neuralink", "name": "Neuralink", "tier": "primary", "note": "官方。"},
    {"handle": "boringcompany", "name": "Boring Company", "tier": "primary", "note": "官方。"},
    {"handle": "Teslarati", "name": "Teslarati", "tier": "inner", "note": "新闻聚合，非官方。"},
    {"handle": "SawyerMerritt", "name": "Sawyer Merritt", "tier": "inner", "note": "交付与监管跟踪。"},
    {"handle": "WholeMarsBlog", "name": "Whole Mars Catalog", "tier": "inner", "note": "FSD 实测圈，偏多。"},
    {"handle": "Teslaconomics", "name": "Teslaconomics", "tier": "inner", "note": "产能与交付估算。"},
    {"handle": "Erdayastronaut", "name": "Everyday Astronaut", "tier": "research", "note": "发射与工程解释。"},
    {"handle": "NASASpaceflight", "name": "NASASpaceflight", "tier": "research", "note": "发射现场与进度。"},
    {"handle": "thesheetztweetz", "name": "Michael Sheetz", "tier": "research", "note": "航天商业报道。"},
    {"handle": "SciGuySpace", "name": "Eric Berger", "tier": "research", "note": "高质量航天新闻。"},
    {"handle": "TroyTeslike", "name": "Troy Teslike", "tier": "research", "note": "交付估算模型。"},
    {"handle": "garyblack00", "name": "Gary Black", "tier": "bear", "note": "固定空头/质量质疑。必须看。"},
    {"handle": "farzyness", "name": "Farzad Mesbahi", "tier": "inner", "note": "FSD / 机器人访谈，偏多。"},
    {"handle": "Teslascope", "name": "Teslascope", "tier": "research", "note": "FSD 里程与版本跟踪。"},
    {"handle": "jaketropolis", "name": "Jake Shaw", "tier": "research", "note": "航天产业跟踪。"},
]

MEDIA_SOURCES = [
    {"id": "x-elonmusk", "platform": "x", "name": "Elon Musk", "url": "https://x.com/elonmusk", "tier": "primary", "note": "一手指引。先分类再读。"},
    {"id": "x-tesla", "platform": "x", "name": "Tesla", "url": "https://x.com/tesla", "tier": "primary", "note": "官方产品与交付。"},
    {"id": "x-spacex", "platform": "x", "name": "SpaceX", "url": "https://x.com/SpaceX", "tier": "primary", "note": "发射与星链官方。"},
    {"id": "x-xai", "platform": "x", "name": "xAI", "url": "https://x.com/xai", "tier": "primary", "note": "Grok / 算力。"},
    {"id": "ir-tesla", "platform": "web", "name": "Tesla 投资者关系", "url": "https://ir.tesla.com/", "tier": "primary", "note": "财报、交付、股东信原文。"},
    {"id": "web-spacex", "platform": "web", "name": "SpaceX Updates", "url": "https://www.spacex.com/updates", "tier": "primary", "note": "发射与工程进展原文。"},
    {"id": "yt-everyday", "platform": "youtube", "name": "Everyday Astronaut", "url": "https://www.youtube.com/@EverydayAstronaut", "tier": "research", "note": "Starship 工程深解。"},
    {"id": "yt-nsf", "platform": "youtube", "name": "NASASpaceflight", "url": "https://www.youtube.com/@NASASpaceflight", "tier": "research", "note": "发射现场与 Starbase。"},
    {"id": "yt-spacerace", "platform": "youtube", "name": "The Space Race", "url": "https://www.youtube.com/@TheSpaceRaceYT", "tier": "research", "note": "航天产业周报。"},
    {"id": "yt-marcus", "platform": "youtube", "name": "Marcus House", "url": "https://www.youtube.com/@MarcusHouse", "tier": "research", "note": "Starship 进度可视化。"},
    {"id": "yt-tesladaily", "platform": "youtube", "name": "Tesla Daily", "url": "https://www.youtube.com/@TeslaDaily", "tier": "inner", "note": "Tesla 日更，偏多但信息密度高。"},
    {"id": "yt-tlf", "platform": "youtube", "name": "The Limiting Factor", "url": "https://www.youtube.com/@thelimitingfactor", "tier": "research", "note": "电池与 4680 拆解，质量高。"},
    {"id": "yt-farzad", "platform": "youtube", "name": "Farzad", "url": "https://www.youtube.com/@farzad", "tier": "inner", "note": "FSD / Optimus 访谈。偏多，当叙事温度计。"},
    {"id": "yt-tosv", "platform": "youtube", "name": "Tesla Owners Silicon Valley", "url": "https://www.youtube.com/@teslaownerssv", "tier": "inner", "note": "活动与访谈原片。"},
    {"id": "x-sawyer", "platform": "x", "name": "Sawyer Merritt", "url": "https://x.com/SawyerMerritt", "tier": "inner", "note": "交付、召回、监管。"},
    {"id": "x-gary", "platform": "x", "name": "Gary Black", "url": "https://x.com/garyblack00", "tier": "bear", "note": "固定空头。必须对照着看。"},
    {"id": "x-sheetz", "platform": "x", "name": "Michael Sheetz", "url": "https://x.com/thesheetztweetz", "tier": "research", "note": "航天商业报道。"},
    {"id": "x-berger", "platform": "x", "name": "Eric Berger", "url": "https://x.com/SciGuySpace", "tier": "research", "note": "Ars 航天，质量高。"},
    {"id": "web-teslarati", "platform": "web", "name": "Teslarati", "url": "https://www.teslarati.com/", "tier": "inner", "note": "Tesla / SpaceX 快讯。"},
    {"id": "web-electrek", "platform": "web", "name": "Electrek", "url": "https://electrek.co/", "tier": "inner", "note": "电动车与能源。"},
    {"id": "web-ars", "platform": "web", "name": "Ars Technica Space", "url": "https://arstechnica.com/space/", "tier": "research", "note": "航天深度。"},
    {"id": "web-notatesla", "platform": "web", "name": "Not a Tesla App", "url": "https://www.notateslaapp.com/", "tier": "research", "note": "软件版本与 FSD 更新。"},
]

NEWS_FEEDS = [
    {"id": "teslarati", "name": "Teslarati", "url": "https://www.teslarati.com/feed/"},
    {"id": "electrek", "name": "Electrek", "url": "https://electrek.co/feed/"},
    {"id": "nsf", "name": "NASASpaceflight", "url": "https://www.nasaspaceflight.com/feed/"},
    {"id": "spacecom", "name": "Space.com", "url": "https://www.space.com/feeds/all"},
    {"id": "cnbc_tesla", "name": "CNBC Tesla", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15837362"},
]

KIND_FACT = "fact"
KIND_NARRATIVE = "narrative"
KIND_SPECULATION = "speculation"
