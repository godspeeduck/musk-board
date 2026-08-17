import { useEffect, useMemo, useState } from "react";
import { api, type MuskX, type MuskXPost } from "../lib/api";

const KIND_LABEL: Record<string, string> = {
  original: "原创",
  quote: "引用",
  reply: "回复",
  ack: "应和",
  repost: "转发",
};

const THEME_ZH: Record<string, string> = {
  tesla: "Tesla",
  fsd: "FSD",
  robotaxi: "Robotaxi",
  spacex: "SpaceX",
  starship: "Starship",
  starlink: "星链",
  xai: "xAI / Grok",
  terafab: "Terafab",
  energy: "能源",
  neuralink: "Neuralink",
  x_platform: "X 平台",
  politics: "政治",
};

export function MuskXPage() {
  const [data, setData] = useState<MuskX | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [theme, setTheme] = useState<string>("all");
  const [onlyInvest, setOnlyInvest] = useState(true);

  useEffect(() => {
    const load = () =>
      api
        .muskX()
        .then(setData)
        .catch((e) => setErr(e instanceof Error ? e.message : "加载失败"));
    void load();
    const on = () => void load();
    window.addEventListener("musk-refresh", on);
    return () => window.removeEventListener("musk-refresh", on);
  }, []);

  const posts = useMemo(() => {
    if (!data) return [];
    return data.posts.filter((p) => {
      if (onlyInvest && !p.relevant) return false;
      if (theme !== "all" && !(p.themes || []).includes(theme)) return false;
      return true;
    });
  }, [data, theme, onlyInvest]);

  if (err) return <div className="rounded-2xl bg-ink-800 p-8 text-down">{err}</div>;
  if (!data) return <div className="rounded-2xl bg-ink-800 p-8 text-mist">正在抓他最近的帖和回复…</div>;

  const p = data.profile;
  const maxCad = Math.max(1, ...data.cadence.map((c) => c.count));

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-lg">马斯克贴文</h1>
        <p className="text-[13px] text-mist">
          近距离看他在说什么、转谁、以及关注数有没有动。不是秒级行情源。{data.note}
        </p>
      </div>

      <section className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Stat k="关注中" v={p.following} extra={deltaText(data.following_delta)} />
        <Stat k="粉丝" v={p.followers} />
        <Stat k="样本贴文" v={data.stats.n} extra={`投资相关 ${data.stats.relevant}`} />
        <Stat k="带时间表口气" v={data.stats.promises} extra="will / 年底 / next month" />
      </section>

      <section className="grid gap-4 lg:grid-cols-12">
        <article className="rounded-2xl bg-ink-800 p-5 shadow-panel lg:col-span-8">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-[15px]">主题</h2>
            <label className="text-[12px] text-mist">
              <input
                type="checkbox"
                className="mr-1 align-middle"
                checked={onlyInvest}
                onChange={(e) => setOnlyInvest(e.target.checked)}
              />
              只看投资相关
            </label>
          </div>
          <div className="mt-3 flex flex-wrap gap-1.5">
            <Chip active={theme === "all"} onClick={() => setTheme("all")}>
              全部 {data.stats.n}
            </Chip>
            {data.themes.map((t) => (
              <Chip key={t.id} active={theme === t.id} invest={t.invest} onClick={() => setTheme(t.id)}>
                {t.label} {t.count}
              </Chip>
            ))}
          </div>
          <div className="mt-4">
            <div className="text-[12px] text-mist">近 14 天发帖节奏（UTC 日）</div>
            <div className="mt-2 flex items-end gap-1">
              {data.cadence.map((c) => (
                <div key={c.date} className="flex flex-1 flex-col items-center gap-1">
                  <div
                    className="w-full rounded-sm bg-fact/70"
                    style={{ height: `${8 + (c.count / maxCad) * 56}px`, opacity: c.count ? 1 : 0.2 }}
                    title={`${c.date} · ${c.count}`}
                  />
                  <span className="text-[9px] text-mist">{c.date.slice(8)}</span>
                </div>
              ))}
            </div>
          </div>
        </article>

        <article className="rounded-2xl bg-ink-800 p-5 shadow-panel lg:col-span-4">
          <h2 className="text-[15px]">最近在转谁 / 提谁</h2>
          <p className="mt-1 text-[12px] text-mist">引用和 @，比关注列表更容易接到。</p>
          <ul className="mt-3 space-y-2 text-[13px]">
            {data.mentions.length === 0 && <li className="text-mist">这一批样本里还没有稳定的提及。</li>}
            {data.mentions.map((m) => (
              <li key={m.handle} className="flex justify-between gap-2">
                <a href={m.url} target="_blank" rel="noreferrer" className="text-fact hover:text-paper">
                  @{m.handle}
                </a>
                <span className="font-mono text-mist">{m.count}</span>
              </li>
            ))}
          </ul>
        </article>
      </section>

      <section className="rounded-2xl bg-ink-800 p-5 shadow-panel">
        <div className="flex items-baseline justify-between gap-3">
          <h2 className="text-[15px]">时间线</h2>
          <span className="text-[11px] text-mist">
            原创 {data.stats.originals} · 引用 {data.stats.quotes} · 回复 {data.stats.replies} · 应和 {data.stats.acks}
          </span>
        </div>
        <ul className="mt-4 space-y-3">
          {posts.length === 0 && <li className="text-[13px] text-mist">这个过滤条件下没有帖。</li>}
          {posts.map((post) => (
            <PostCard key={post.id} post={post} />
          ))}
        </ul>
      </section>

      <section className="grid gap-4 lg:grid-cols-2">
        <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <h2 className="text-[15px]">关注 / 取消关注</h2>
          <p className="mt-2 text-[13px] text-mist">
            X 不提供「他刚关了谁」的接口。我们能做的是每次刷新记下关注数。数字变了，再自己去 following 页核对。
          </p>
          <div className="mt-3 font-mono text-[22px]">
            {p.following ?? "—"}
            <span className="ml-2 text-[13px] text-mist">{deltaText(data.following_delta)}</span>
          </div>
          {data.last_follow_change && (
            <p className="mt-1 text-[12px] text-narr">
              最近一次数量变化 {data.last_follow_change.taken_at.replace("T", " ").slice(0, 16)} UTC ·{" "}
              {deltaText(data.last_follow_change.following_delta)}
            </p>
          )}
          <ul className="mt-3 space-y-1 text-[12px] text-mist">
            {(data.following_history || []).slice(0, 6).map((h) => (
              <li key={h.taken_at}>
                {h.taken_at.replace("T", " ").slice(0, 16)} · 关注 {h.following ?? "—"} · 粉丝{" "}
                {h.followers?.toLocaleString() ?? "—"}
              </li>
            ))}
          </ul>
        </article>

        <article className="rounded-2xl bg-ink-800 p-5 shadow-panel">
          <h2 className="text-[15px]">想更近，还该盯这些</h2>
          <ul className="mt-3 list-disc space-y-2 pl-4 text-[13px] text-paper/90">
            {data.advice.map((a) => (
              <li key={a}>{a}</li>
            ))}
          </ul>
          <div className="mt-4 flex flex-wrap gap-2">
            {data.watch.map((w) => (
              <a
                key={w.url}
                href={w.url}
                target="_blank"
                rel="noreferrer"
                title={w.why}
                className="rounded-full bg-ink-900 px-2 py-1 text-[11px] text-fact hover:text-paper"
              >
                {w.name}
              </a>
            ))}
          </div>
        </article>
      </section>

      {data.errors && data.errors.length > 0 && (
        <p className="text-[11px] text-slip">{data.errors.join(" · ")}</p>
      )}
      <p className="text-[11px] text-mist">
        {data.source} · {data.as_of.replace("T", " ")} UTC
      </p>
    </div>
  );
}

function PostCard({ post }: { post: MuskXPost }) {
  return (
    <li className="rounded-xl bg-ink-900 p-4">
      <div className="mb-2 flex flex-wrap items-center gap-2 text-[11px]">
        <span className="rounded-full bg-ink-800 px-2 py-0.5 text-narr">{KIND_LABEL[post.kind] || post.kind}</span>
        {post.relevant && <span className="rounded-full bg-fact/15 px-2 py-0.5 text-fact">投资相关</span>}
        {post.promise && <span className="rounded-full bg-spec/15 px-2 py-0.5 text-spec">像在给时间表</span>}
        {(post.themes || []).map((t) => (
          <span key={t} className="text-mist">
            {THEME_ZH[t] || t}
          </span>
        ))}
        <span className="ml-auto font-mono text-mist">{post.created_at.replace("T", " ").slice(0, 16)} UTC</span>
      </div>
      <a href={post.url} target="_blank" rel="noreferrer" className="block text-[15px] leading-snug hover:text-fact">
        {post.text_zh || post.text || "（无文字）"}
      </a>
      {post.text_zh && post.text_zh !== post.text && (
        <div className="mt-1 text-[12px] text-mist">{post.text}</div>
      )}
      {post.quote_text && (
        <div className="mt-2 rounded-lg border border-white/10 px-3 py-2 text-[12px] text-mist">
          引用 @{post.quote_handle}：{post.quote_text_zh || post.quote_text}
        </div>
      )}
      <div className="mt-2 font-mono text-[11px] text-mist">
        {post.likes != null ? `赞 ${post.likes.toLocaleString()}` : ""}
        {post.views != null ? ` · 浏览 ${post.views.toLocaleString()}` : ""}
        {post.reposts != null ? ` · 转发 ${post.reposts.toLocaleString()}` : ""}
      </div>
    </li>
  );
}

function Stat({ k, v, extra }: { k: string; v?: number | null; extra?: string }) {
  return (
    <div className="rounded-2xl bg-ink-800 p-4 shadow-panel">
      <div className="text-[11px] text-mist">{k}</div>
      <div className="font-mono text-[22px]">{v == null ? "—" : v.toLocaleString()}</div>
      {extra && <div className="text-[11px] text-mist">{extra}</div>}
    </div>
  );
}

function Chip({
  active,
  invest,
  onClick,
  children,
}: {
  active: boolean;
  invest?: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded-full px-2.5 py-1 text-[12px] ${
        active ? "bg-paper text-ink-950" : invest ? "bg-fact/15 text-fact" : "bg-ink-900 text-mist"
      }`}
    >
      {children}
    </button>
  );
}

function deltaText(n?: number | null) {
  if (n == null || n === 0) return "相对上次持平";
  return n > 0 ? `相对上次 +${n}` : `相对上次 ${n}`;
}
