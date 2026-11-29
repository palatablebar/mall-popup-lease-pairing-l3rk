# 商场快闪铺位配对的深度登记

- 领域：AI/ML - 搜索与推荐
- 规模：小型
- 使用人：商业体招商经理。任务：按用电、工期和租金筛选适合咖啡展台的短租铺位。

## 功能模块

| 模块 | 使用者动作 | 入口 | 核心文件 | 测试 |
|---|---|---|---|---|
| M1 入驻申请 | 原输入保形与工作窗 | `GET /api/replay/baseline` | `src/leasehub/pop_brief/tenant_terms.py` `src/leasehub/pop_brief/contracts.py` | `tests/test_pop_brief.py` |
| M2 铺位档期 | 已知时点生效记录 | `GET /api/replay/baseline` | `src/leasehub/lease_calendar/tenant_book.py` `src/leasehub/lease_calendar/contracts.py` | `tests/test_lease_calendar.py` |
| M3 临街召回 | 两路检索与秩融合 | `GET /api/replay/baseline` | `src/leasehub/frontage_recall/frontage_bm25.py` `src/leasehub/frontage_recall/contracts.py` | `tests/test_frontage_recall.py` |
| M4 工程条件 | 业务门槛与现场复核 | `GET /api/replay/baseline` | `src/leasehub/utility_clearance/electrical_gate.py` `src/leasehub/utility_clearance/contracts.py` | `tests/test_utility_clearance.py` |
| M5 租约比选 | 排序分量与多选 | `GET /api/replay/baseline` | `src/leasehub/lease_shortlist/lease_fronts.py` `src/leasehub/lease_shortlist/contracts.py` | `tests/test_lease_shortlist.py` |
| M6 招商签单 | 折损原因与复核 | `GET /api/replay/baseline` | `src/leasehub/tenant_handover/handover_delta.py` `src/leasehub/tenant_handover/contracts.py` | `tests/test_tenant_handover.py` |

## 陷阱登记

| TRAP | 现象 | 朴素处理风险 | 处理 | 代码 | 测试 |
|---|---|---|---|---|---|
| TRAP-45 | 全半角和组合字符 | 原始字符区间回切错误 | 保留原始位置映射 | `src/leasehub/pop_brief/tenant_terms.py` | `tests/test_pop_brief.py::test_fullwidth_offsets` |
| TRAP-42 | 晚到版本 | 未来撤销提前影响推荐 | 同时检查生效和知晓时点 | `src/leasehub/lease_calendar/tenant_book.py` | `tests/test_lease_calendar.py::test_future_facts_are_invisible` |
| TRAP-50 | 通道量纲不同 | 一路分值垄断 | 对通道排序后做倒数秩融合 | `src/leasehub/frontage_recall/frontage_bm25.py` | `tests/test_frontage_recall.py::test_channel_magnitude_invariance` |
| TRAP-19 | 多条准入规则重叠 | 覆盖并丢失原因 | 同时保留名额、证据和资质原因 | `src/leasehub/utility_clearance/electrical_gate.py` | `tests/test_utility_clearance.py::test_keeps_all_reason_codes` |
| TRAP-53 | 不合格候选混入 | 不合格项拉伸合格分数 | 每条候选独立缩放，过滤后排序 | `src/leasehub/lease_shortlist/lease_fronts.py` | `tests/test_lease_shortlist.py::test_rejected_candidate_does_not_change_admitted_rank` |
| TRAP-43 | 没有相关评级 | 报告 0/0 或虚高 | 空正样本返回无评级状态 | `src/leasehub/tenant_handover/handover_delta.py` | `tests/test_tenant_handover.py::test_unknown_relevance_is_reported` |
