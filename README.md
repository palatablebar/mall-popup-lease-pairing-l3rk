# 商场快闪铺位配对

商业体招商经理使用工作台按用电、工期和租金筛选适合咖啡展台的短租铺位。仓库样本为构造数据，复现正常请求、额外限制拒绝和晚到状态更新。

## 启动

运行 `docker compose up --build -d` 后打开 [工作台](http://127.0.0.1:18200)。
使用 `docker compose exec -T app python -m pytest -q` 验证，退出运行 `docker compose down`。

## 复核

1. 选择单据，调整查询和供电等限制并回放。
2. 在「临街召回」查看召回依据，在「工程条件」查看各候选入围或停用原因。
3. 查看「租约比选」的结果和分数贡献，再下载 CSV 并保存回放摘要。

容器命令 `docker compose exec -T app python -m leasehub.cli replay baseline` 输出相同的 JSON。
接口定义位于 `/docs`。可用 `POST /api/search` 回放自有单据和候选，字段见 [业务规格](docs/SPEC.md)。
独立模块与边界测试见 [深度登记](docs/DEPTH.md)。
