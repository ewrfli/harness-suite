---
name: harness-archive
description: 同步正式规格并归档已完成的变更
---

核对提案、设计、全部任务和 tasks.md#验收检查点 已完成。
每项 AC 须有 tasks.md#执行与验证 的通过证据，review.md 最新适用独立评审须引用对应轮次、通过且无阻塞项。
核实提交及工作区内容摘要（含新增、删除），纯勾选和流程记录除外。证据过期则返回验证和复审。

生成 archive.md，记录变更摘要、时间、验证与评审结论。项目根目录执行：

```sh
python3 .agents/skills/harness-archive/sync_specs.py openspec/changes/<change-id>
```

旧变更无增量且无基线可跳过同步。有增量缺基线先返回规划。同步失败保留活动目录，不刷新基线。
核对正式规格并记录结果，移动完整目录至 openspec/changes/archive/<change-id>-<timestamp>/，不得覆盖。
核对文件清单后追加 archive/index.md 索引。

## 旧格式兼容

前置检查也适用于旧变更。若实现或验证记录仍在 implementation.md、verification.md，按任务、版本和时间核实后可替代对应的新章节。旧清单没有验收检查点时，用已完成的任务、有效验证证据和明确的独立评审结论核对。缺少轮次编号时直接引用文件和记录位置。混用两种格式时，按实际变更和先后顺序判断，旧通过不能覆盖后续失败。保留原文件，无需迁移或重写。
