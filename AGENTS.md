# AGENTS.md

## 项目说明

本仓库采用 Harness 风格工作流：

- OpenSpec 负责定义需求与变更工件
- AI 编程代理在项目规则内执行
- 实现与评审分离
- 按已配置的平台权限、Hooks 和 CI 执行硬约束；规则文本本身无法拦截工具调用

## 首先阅读

1. `docs/architecture/index.md` - 架构总览
2. `docs/product/index.md` - 产品规则
3. `docs/standards/testing.md` - 测试规范
4. `docs/standards/database.md` - 数据库规范
5. `openspec/specs/` - 系统规格
6. `openspec/changes/<change-id>/` - 当前变更工件
7. `docs/architecture/implicit-contracts.md` - 隐性业务约定

## 工作规则

- **没有 OpenSpec change，不允许直接开始开发**
- 不允许超出 `tasks.md` 自行扩需求
- 每完成一个里程碑，都必须运行相关检查
- 修改数据库、配置、高风险业务时，必须明确说明影响范围
- 合并前必须经过 review 和 verify

## 受保护目录

禁止直接写入以下受保护路径。设计涉及这些路径时说明影响并交由团队按权限流程处理，不得绕过拦截。

- `src/main/resources/application*.yml`
- `src/main/resources/bootstrap*.yml`
- `src/main/resources/db/`
- `sql/`
- `deploy/`
- `infra/`
- `secrets/`

## 必须遵守的工作流程

1. **开始实现前**，必须先阅读对应的 OpenSpec change：
   - `openspec/changes/<change-id>/proposal.md` - 需求提案
   - `openspec/changes/<change-id>/design.md` - 技术方案
   - `openspec/changes/<change-id>/tasks.md` - 执行任务

2. 修改代码前，**先总结本次需求范围**

3. **只允许实现 `tasks.md` 中明确列出的内容**

4. 每完成一个里程碑，必须执行相关检查

5. 最终输出简短总结，包括：
   - 改动了哪些类/文件
   - 跑了哪些测试
   - 还存在哪些风险

## 架构规则

- **Controller** 只负责参数接收、返回结果，不写核心业务逻辑
- **业务逻辑必须放在 Service / Domain 层**
- Controller 不允许直接调用 Mapper / Repository
- Service 不允许直接依赖 Web 层对象
- DTO/VO 不允许直接当作持久化实体使用
- 涉及数据库查询变更时，必须关注索引、分页、条件范围和 N+1 风险
- 新增外部依赖时，必须在 design.md 中说明理由

## 测试规则

- 任何行为变化都必须补充至少一个相关测试
- Service 层变更优先补单元测试
- Controller/API 行为变更优先补集成测试
- Bug 修复在条件允许时必须补 regression test
- 修改 SQL / Mapper 时，必须至少说明验证方式

## 事务与数据规则

- 涉及写操作时，必须明确事务边界
- **不允许无条件全表更新/删除**
- 批量操作必须说明范围控制条件
- 修改数据库脚本、迁移文件、核心 SQL 时必须谨慎，必要时停止并请求确认

**禁止操作**：
- 部署、推送、生产环境相关命令
- 如果需求边界不清楚，应停止并报告，**不允许自行脑补需求**

## 内置工作流程

全部记录写入同一个 `openspec/changes/<change-id>/`，按验收编号关联。各阶段使用内嵌方法，遵守项目范围、权限和分工。不能根据通用开发方法自行扩大需求、创建工作树或提交代码。

- plan 比较方案并将验收标准拆成可验证的任务。
- apply 在 `tasks.md` 的“执行与验证”中按轮次追加实际改动、关键决定、版本和检查结果。
- review 请求独立评审，由主持者在 `review.md` 引用验证轮次并跟踪反馈。修复后重新验证和复审。
- archive 仅在当前改动通过验证和独立评审后归档整个目录。旧变更可沿用已核实的独立实现和验证记录，保留原文件。

## 技能入口

项目技能位于 `.agents/skills/<名称>/SKILL.md`。下表用斜杠表示技能调用示例，按当前工具的技能选择器或直接指定技能名和参数调用。初始化使用 harness-setup。
通用约束以本文件为准，评审标准见 REVIEW.md，专项技术细节查对应 docs 文档。按任务加载相关规格和变更；缺失文件如实说明。规则冲突时暂停受影响操作，不自行放宽权限。

## 主流程命令

| 命令 | 用途 |
|------|------|
| `/harness-propose <名称>` | 创建新需求 |
| `/harness-plan <change-id>` | 战略设计 + 任务分解 |
| `/harness-apply <change-id>` | 执行实现 |
| `/harness-review <change-id>` | 并行评审 |
| `/harness-archive <change-id>` | 归档完成变更 |

## 辅助命令

辅助命令不属于必经流程，由用户按需手动调用，不得替代或自动插入主流程。

| 命令 | 用途 |
|------|------|
| `/harness-grillme [change-id]` | 访谈式拷问：带 change-id 时针对 proposal 或 design/tasks 挖弱点并在确认后回写补全；不带参数时进入项目 docs/代码的纯问答模式，不改文件 |
| `/harness-knowledge` | 查看和管理捕获的隐性知识库 |
