---
name: harness-archive
description: 归档完成的 change，将变更记录移入 archive 目录
---

# 归档变更

## 用途
将完成的 change 工件归档到 archive 目录，保持 openspec 工作区整洁。

## 使用方式

```
/harness-archive <change-id>
```

## 执行流程

### 第一步：前置检查

先读文末“旧格式兼容”。已有旧记录时按兼容规则定位证据，再逐项检查。

```
检查 openspec/changes/<change-id>/ 是否存在，核对 proposal.md、design.md 和 tasks.md。
确认所有任务和 tasks.md#验收检查点 均已勾选。逐条从 AC 找到任务和 tasks.md#执行与验证 中有效的通过证据。
确认 review.md 最新适用轮次为独立评审通过，引用的验证覆盖当前实现，无未解决阻塞项。
比对当前版本和变更范围内实际内容，包括未提交、新增和删除文件。排除纯勾选和流程记录的更新。
任一缺失、过期、存在阻塞项或仅有条件通过时停止，不移动目录。提示回到 apply 补验证或 review 复审。
证据互相矛盾且无法确定有效记录时也停止。不得仅凭勾选、旧轮次通过或相同提交号归档。
```

### 第二步：生成归档记录

在当前 change 下写入 archive.md，引用 tasks.md 中的任务与验证记录及 review.md 中的评审结论。旧格式直接引用原实现和验证文件中的具体记录位置。

```markdown
# <change-id> - 归档记录

## 基本信息
- change-id: <change-id>
- 创建时间：
- 完成时间：
- 归档时间：

## 需求摘要
<!-- 来自 proposal.md -->

## 技术方案摘要
<!-- 来自 design.md -->

## 实现摘要
<!-- 来自 apply 阶段的摘要 -->

## 评审结论
<!-- 来自 review 阶段的综合结论 -->

## 变更文件清单
<!-- 列出所有改动的文件 -->
```

### 第三步：自动同步正式规格并归档

先确认归档目标不存在。核对行为变化与增量一致，缺漏时回到 plan。仅在前置检查通过后，从项目根目录执行以下命令（将 python3 替换为本机可用的 Python 3.6+ 命令，如 python、py -3 或 python3.11），不加 `--prepare`。

```bash
python3 .agents/skills/harness-archive/sync_specs.py openspec/changes/<change-id>
```

工具先核对所有增量和规划基线，再创建或更新 `openspec/specs/<capability>/spec.md`。失败立即停止，保留活动变更，禁止自动刷新基线。核对正式规格和未受影响的需求，在 archive.md 记录结果，成功后才移动目录。若同步后移动中断，可以重跑。旧变更没有增量及基线时沿用原流程，有增量但无基线须先核实并补做规划校验。


```
源：openspec/changes/<change-id>/
目标：openspec/changes/archive/<change-id>-<timestamp>/

移动整个 change 目录，保留所有工件、已有 specs/、历史记录和附件。
目标已存在时不要覆盖。移动后核对文件清单，成功后再更新索引。
```

### 第四步：更新 archive 索引

```
openspec/changes/archive/index.md（如不存在则创建）
追加归档记录索引
```

### 第五步：确认

```markdown
归档完成！

归档位置：openspec/changes/archive/<change-id>-<timestamp>/
工作区状态：openspec/changes/<change-id>/ 已清理

当前 OpenSpec 工作区状态：
  - 进行中：<其他进行中的 change 数量>
  - 已归档：<归档总数>

可开始新需求：/harness-propose <需求名称>
```

## 旧格式兼容

前置检查也适用于旧变更。若实现或验证记录仍在 implementation.md、verification.md，按任务、版本和时间核实后可替代对应的新章节。旧清单没有验收检查点时，用已完成的任务、有效验证证据和明确的独立评审结论核对。缺少轮次编号时直接引用文件和记录位置。混用两种格式时，按实际变更和先后顺序判断，旧通过不能覆盖后续失败。保留原文件，无需迁移或重写。
