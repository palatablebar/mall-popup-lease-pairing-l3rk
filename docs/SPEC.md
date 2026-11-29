# 商场快闪铺位配对业务规格

商业体招商经理的默认限制为 `供电` min 18 kW、`租金` max 3500 元/日、`可布展` min 8 小时。`min` 和 `max` 均含边界，`tN` 表示中心值 ±N。
必备资格为「给排水」。若命中「重油烟」或「碳钢风管」则停用。
现场记录需带 `single_phase`、`certificate_kw`、`surcharge` 三项，该记录附加排序分量「含清场费后的预算余量」。

## 请求与回放

- `POST /api/replay/baseline` 接收 `query`、`as_of`、`thresholds`、`limit`、`principal`、`window`、`essentials`。其中 `query` 必填。时间为记录日相对业务起点的整数分钟，时间窗左闭右开。`limit` 在 1–20 之间。
- `POST /api/search` 以整个场景为请求体，含上述 `request` 及 `records`。`records` 每条有 `code`、`title`、`description`、`group`、三个 `measures`、`permits`、`grade`（0–100）、`observations`、半开 `effective`、`recorded`、`revision`、`facts`、可选 `readers`、`reservations`、`withdrawn`。
- 当前项目的完整字段和值见 `sample_data/short_lease_book.json`。预置班组属于回放数据，系统预置资料无公网依赖。
- `judgments` 为可选的人工相关等级（0–3）。以通过时点与读取限制的可见候选为参与比较的总体。

## 排序与对账

主路为「倒排 BM25」，另外两路为请求词覆盖和「机电租金」现场字段信号。每路以同分同秩处理，合并基础分为 `Σ 1/(12+rank)`。
三项业务余量各除以 `max(1, 实际值, 门槛)`。历史复核统计向 72 分先验收缩，相当于四次预先观察。
工作台同时保留召回分、排序分量、准入原因和复核指标。指标未评估时为 `null`。
快照、召回、过滤、入选按候选 ID 对账。回放摘要使用排序后的 JSON UTF-8 字节做 SHA-256。
