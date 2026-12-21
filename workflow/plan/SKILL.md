---
name: harness-plan
description: 对已有 OpenSpec 提案做方案取舍与任务拆解，生成或更新 design.md 和 tasks.md
---

# 战略设计与任务分解

`/harness-plan <change-id>` 只在 `openspec/changes/<change-id>/` 写设计、计划、增量规格和基线。缺少 proposal.md 时提示先创建提案。不要修改业务代码、另建计划目录、自动提交或启动实现。

## 1. 先查事实，再澄清目标

- 阅读项目规则、提案、已有设计和任务、相关规格及 docs 下的架构、产品、测试、数据库和隐性约定。沿调用方、实现入口和测试追踪现有行为。查不到的事实标为未知。
- 用一个具体场景复述谁在什么条件下需要什么结果，指出当前行为、成功标准和不可接受的副作用。沿用已确认的验收编号和决定。不要把模板示例当需求。
- 仅在答案影响范围、验收、兼容性或风险时提问。意图不清时先用开放问题了解原因。已有明确取舍时说明选项及后果，一次问最关键的一项。项目能回答的先自行查证。
- 例：提案要求“禁用用户后不能登录”，原会话仍有效。先查令牌校验路径。若规格未定义存量会话，询问禁用后已登录会话应何时失效，说明答案会改变校验位置和测试范围。

## 2. 比较方案，检验设计是否足以实施

1. 优先复用现有机制，排除超范围方案。有实际选择时比较 2–3 种路径的复杂度、兼容性、失败恢复和测试成本，给出推荐。只有一条可行路径时说明约束。已授权的技术选择自行决定并注明理由。
2. 用正常与异常输入走一遍数据流，列出状态如何变化、调用方看到什么、失败后如何恢复。接口或界面有歧义时给出小样例。高风险修改明确影响范围、事务、迁移和回滚。
3. 假设下一位执行者只能看到工件，哪些值、类型、权限或边界仍需靠猜？回查代码解决技术问题。涉及需求取舍的先取得用户决定。未解决时保留草案和待决项，不标记计划就绪。

## 3. 写入 design.md

小改动可合并段落，删除不适用的空章节。保留原有手写内容、已确认决定和历史修订。

```markdown
---
name: <change-id>
status: designed
---

# 技术方案：<change-id>

## 目标和选型
<!-- AC、现状证据、备选方案与取舍，分清用户决定和技术假设 -->

## 详细设计
<!-- 模块职责、接口签名、数据结构、上下游、正常与异常示例 -->

## 影响范围与风险
<!-- 受保护路径、兼容性、依赖理由、事务、迁移、风险等级、缓解和回滚 -->

## 测试策略
<!-- 按 AC 列出输入、预期可观察结果、回归范围与环境限制 -->
```

## 4. 写入 tasks.md

一项任务交付一个可单独检查的行为。列明新增、修改和测试文件，按依赖排序。复杂任务拆成“失败用例 → 最小实现 → 重跑与回归”，给出测试名、关键断言和真实命令。避免“完善逻辑”“做好测试”之类无法验收的步骤。

```markdown
---
name: <change-id>
status: planned
---

# 执行任务：<change-id>

## 任务列表

### M1 <里程碑>
- [ ] 1.1（AC1）<行为>，涉及 <实现和测试路径>，依赖 <任务或无>
  - 接口：<提供或消费的签名、字段及约束，若适用>
  - 检查：<命令或步骤>，预期 <具体断言和结果>

## 评审重点
<!-- 易遗漏的输入类别、失败模式、兼容性风险与对应测试 -->

## 执行与验证
<!-- apply 按轮次追加实际记录，保留历史。计划阶段不预填结果。 -->

## 验收检查点
- [ ] 各项验收有当前版本的验证证据
- [ ] 独立评审通过
```

## 5. 准备增量规格

对新增、修改或删除的可观察行为，读取 `openspec/specs/<capability>/spec.md`，在当前 change 的 `specs/<capability>/spec.md` 写增量。能力名用小写英文、数字和连字符。正式规格尚未记录该需求时用 ADDED，包含本次确认的完整行为。禁止直接修改正式规格。纯内部变更无需增量。

```markdown
## ADDED Requirements

### Requirement: 用户详情查询
系统 SHALL 只返回允许公开的字段。

#### Scenario: 查询成功
- **WHEN** 有权限的用户查询详情
- **THEN** 响应中不包含密码
```

修改用 `## MODIFIED Requirements` 和原需求标题，完整保留仍有效的场景。删除用 `## REMOVED Requirements` 和原需求标题，写明原因。重命名拆成删除和新增。只写有内容的操作段，规格中不用围栏代码块。

从项目根目录运行（将 python3 替换为本机可用的 Python 3.6+ 命令，如 python、py -3 或 python3.11），仅校验并保存 `spec-baseline.json`。失败时修正规格后重试。重新规划先核对并解决正式规格变化，禁止为消除冲突直接刷新基线。

```bash
python3 .agents/skills/harness-archive/sync_specs.py openspec/changes/<change-id> --prepare
```

## 6. 交付前反查

- 从每个 AC 找到任务、测试和预期结果，再从每个任务反查范围依据。补上未覆盖的必要行为，移除无依据的新需求。
- 逐对检查前序任务提供的接口和后续任务使用的参数、类型、空值、错误码。将最容易漏测的场景写入评审重点，必要测试落实到对应任务。
- 重新规划时保留稳定编号、执行记录和未受影响的进度。若范围、契约或验收有实质变化，重新打开受影响任务，清除验证和评审勾选，注明原因。旧结论留作历史。
- 汇报选择和剩余风险。计划就绪后提示 `/harness-apply <change-id>`。

<!--
Superpowers-ZH
MIT License

Copyright (c) 2026 jnMetaCode

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
-->
