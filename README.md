# 马斯克看板

本地个人投研决策台。盯 Elon Musk 相关公司、承诺时间表、情景和盘面，**不给买卖建议、不给目标价**。

## 每天回答 4 件事

1. 有没有新的时间表或现金流故事？
2. 现实交付是兑现还是滑点？
3. 股价现在更像乐观、中性，还是悲观？
4. 有没有真正被触发的二阶标的？

## 页面

| 页 | 用途 |
|---|---|
| 今日 | 五分钟扫描 |
| 信号 | 新闻/指引分类 |
| 台账 | Musk 原话 vs 进度 |
| 情景 | 主题 × 乐观/中性/悲观 |
| 盘面 | TSLA / SPCX 量价、相对纳指、资金与永续 |
| 财报 | Tesla 同比表 + 三年重叠图 |
| 运营 | 交付/产量/FSD/批发/发射同比，Robotaxi 州图，Grok 模型与用户 |
| 贴文 | 马斯克最近帖、主题、关注数快照 |
| 标的 | 公开股 + 观察名单 |

## 本地运行

需要 Python 3.11+、[uv](https://github.com/astral-sh/uv)、Node 20+。

```bash
cd musk-board
make install
make dev
```

打开 http://127.0.0.1:5173

数据在 `~/.musk-board/musk.db`，不出机器。

## 数据口径

- 行情：Yahoo Finance
- 交付 / 财报：Tesla IR、SpaceX S-1
- 发射：Launch Library 2；限流时回退维基百科 Falcon + Starship
- 上海批发：乘联会 / CnEVPost
- Grok：x.ai 官方博客 + SpaceX S-1。没有公司公布的 ARR，页上的年化是 Q1×4 算术
- 贴文：x.com 未登录主页状态 ID + FixTweet。关注名单接不到

数字分事实 / 叙事 / 猜测。接不到的接口会写明来源，不编造。

## 刻意不做

买卖按钮、目标价、用推文预测次日涨跌。
