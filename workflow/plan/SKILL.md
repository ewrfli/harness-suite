---
name: harness-plan
description: 设计方案并拆分可验证的任务
---

依据 proposal.md 和项目现状，仅更新当前变更工件。缺提案或关键需求未定时说明缺口，不进入实施。
design.md 记录选型依据、影响、风险和验证策略。有实际取舍时说明替代方案。
tasks.md 将每项验收关联到具体任务和验证方式，保留以下交接结构。

```markdown
# 执行任务
- [ ] M1 / AC1 <任务与验证方式>

## 执行与验证

## 验收检查点
- [ ] 当前版本各项验收验证通过
- [ ] 独立评审通过
```

重规划保留编号与历史，重新打开受影响任务并撤销失效的验证和评审勾选。
行为变更在 specs/<capability>/spec.md 记录增量。使用 `## ADDED Requirements`、`## MODIFIED Requirements` 或 `## REMOVED Requirements`，每项以 `### Requirement: 名称` 开头，新增和修改包含 `#### Scenario: 场景`。
有增量时从项目根目录校验并保存基线，冲突先核实，不直接刷新基线。

```sh
python3 .agents/skills/harness-archive/sync_specs.py openspec/changes/<change-id> --prepare
```

计划就绪后提示 /harness-apply <change-id>。
