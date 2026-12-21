# Harness Suite

用 OpenSpec 保存需求、设计、实现、验证和评审记录。Harness 已内置所需的 Superpowers 工作方法，无需另装插件。

## 理念

每条验收标准都能追溯到任务、改动和验证结果。独立评审通过后归档完整记录。

## 安装

默认安装项目级 `AGENTS.md`、`REVIEW.md`、`.agents/skills/` 下的 11 个技能及分发许可。加 `--claude` 同时安装 Claude Code 的规则入口、技能副本、reviewer 代理和三个 Hooks。两种模式均不改用户全局配置。安装与初始化分开，安装时不会生成 docs 或 openspec。

### 从业务项目根目录安装

需要 Git 和 Bash 或 PowerShell。安装需要 Python 3.6 或更高的 3.x 版本，建议新装时选择仍受支持的版本。安装脚本会查找 `python3`、`python`、`py -3` 和带版本号的命令（如 `python3.11`）。若提示缺少 Python，请从 [Python 官网](https://www.python.org/downloads/) 安装并加入 PATH，重新打开终端后重试。Claude 写后检查还需要 Bash。以下命令在下载的 main 分支包含新版安装器后适用。使用本地开发版时直接指定本仓库脚本的绝对路径。

```bash
# 通用模式
git clone --branch main --depth 1 https://github.com/ewrfli/harness-suite .harness-suite-tmp && bash .harness-suite-tmp/install.sh --target "$PWD" && rm -rf .harness-suite-tmp

# 或同时启用 Claude Code
git clone --branch main --depth 1 https://github.com/ewrfli/harness-suite .harness-suite-tmp && bash .harness-suite-tmp/install.sh --target "$PWD" --claude && rm -rf .harness-suite-tmp
```

PowerShell 在安装成功后才清理本次下载的目录。Claude 模式在 `-Target` 参数后追加 `-Claude`。

```powershell
git clone --branch main --depth 1 https://github.com/ewrfli/harness-suite .harness-suite-tmp
if ($LASTEXITCODE -ne 0) { throw "Clone failed" }
powershell -NoProfile -ExecutionPolicy Bypass -File .harness-suite-tmp\install.ps1 -Target (Get-Location).Path
if ($LASTEXITCODE -ne 0) { throw "Install failed" }
Remove-Item -LiteralPath .harness-suite-tmp -Recurse -Force
```

### 本地安装与升级

```bash
bash /path/to/harness-suite/install.sh --dry-run
bash /path/to/harness-suite/install.sh --target "$PWD"
bash /path/to/harness-suite/install.sh --target "$PWD" --claude
```

| Bash | PowerShell | 作用 |
|---|---|---|
| `--target` | `-Target` | 缺省使用调用者当前目录 |
| `--claude` | `-Claude` | 额外安装或更新 Claude 适配 |
| `--dry-run` | `-DryRun` | 列出创建、更新、保留的冲突，不写入项目 |
| `--force` | `-Force` | 覆盖所选模式中同路径的规则和 Harness 资源，仍合并 settings.json |
| `--help` | `-Help` | 参数帮助 |
| `--skip-superpowers` | `-SkipSuperpowers` | 兼容旧命令，无实际操作 |

安装器用 `.agents/harness-manifest.json` 记录文件摘要，可识别上一版的原始模板。未知或已定制内容默认保留并列为 Conflict。先预览、备份并逐项合并项目自定义规则，再考虑强制覆盖。保留旧版 CLAUDE.md 时，检查其导入及技术规则是否已迁入 AGENTS.md。已有 Claude 项目升级时始终附加 `--claude` 同步两套技能；通用模式不会删除或刷新既有 Claude 资源。旧变更保留真实验证及评审记录。

### 安装后

新开会话，先检查项目规则和技能列表，再调用 harness-setup。以下斜杠命令是对话示例，使用当前客户端的原生调用方式。

| 工具 | 操作示例 |
|---|---|
| Codex | 在技能选择器选择 `harness-setup`，或输入 `$harness-setup` |
| Antigravity | 在项目对话中要求使用 `harness-setup` 初始化项目 |
| TRAE IDE | 信任项目目录，在设置的规则导入中启用 AGENTS.md，在技能与命令中启用 .agents 技能目录，再选择 `harness-setup`。检查 .trae/skills 中是否有同名技能 |
| Claude Code | 安装时加 `--claude`，在新会话输入 `/harness-setup` |

## 目录结构（源码）

```
harness-suite/
├── setup/                      # 初始化入口
│   └── SKILL.md
├── workflow/                  # 工作流 Skills
│   ├── propose/               # 创建需求
│   ├── plan/                  # 战略设计 + 任务分解
│   ├── apply/                 # 执行实现
│   ├── review/                # 并行评审
│   ├── archive/               # 归档
│   ├── knowledge/             # 知识管理
│   └── grillme/               # 访谈式拷问（辅助命令）
├── review-skills/             # 专项评审
│   ├── prepare-review/        # 变更摘要
│   ├── spring-architecture-review/
│   └── sql-risk-review/
├── agents/
│   └── reviewer.md            # 评审代理
├── hooks/                     # 安全钩子
│   ├── guard_write.py         # 写保护
│   ├── ensure_change_context.py
│   └── run_checks.sh         # 编译检查
├── docs_template/              # doc文档模板（setup时生成）
│   ├── architecture/
│   ├── product/
│   └── standards/
├── AGENTS.md                  # 代理行为规范
├── CLAUDE.md                  # Claude 兼容入口
└── REVIEW.md                  # 评审标准
```

## 快速开始

### 1. 初始化

```bash
# 在项目对话中调用
/harness-setup
```

这将创建项目规约骨架。

### 2. 创建需求

```text
/harness-propose 用户登录功能
```

### 3. 战略设计

```text
/harness-plan user-login-20260409-01
```

对照代码和验收标准比较方案，生成 design.md 和 tasks.md。

### 4. 执行实现

```text
/harness-apply user-login-20260409-01
```

按里程碑实施，直接在 `tasks.md` 中记录本轮改动与实际检查结果。

### 5. 并行评审

```text
/harness-review user-login-20260409-01
```

请求独立评审，并按改动范围执行专项检查。

- `reviewer`（只读主评审）
- `prepare-review`
- `spring-architecture-review`
- `sql-risk-review`

### 6. 归档

```text
/harness-archive user-login-20260409-01
```

归档到 `openspec/changes/archive/`。

### 7. 知识管理（辅助命令）

```text
/harness-knowledge              查看所有知识
/harness-knowledge add          添加新知识
/harness-knowledge edit <id>    编辑知识
/harness-knowledge clean        清理过时知识
```

在 **apply** 和 **review** 阶段会自动捕获隐性知识，也支持手动添加。

### 8. 访谈式拷问（辅助命令）

`/harness-grillme` 是手动辅助命令，不在主流程内、不会被自动触发，用于在关键节点压力测试已有工件：

```text
/harness-grillme <change-id>   # 带 change-id：自动推断拷问 proposal 还是 design/tasks
/harness-grillme               # 不带参数：项目 docs / 代码纯问答，不改文件
```

- **propose 之后**：通读 proposal.md，由 AI 自选最弱点（目标不可度量、非目标缺失、验收标准无法验证等）逐个提问，确认后只补空白、不改手写原文。
- **plan 之后**：通读 design.md / tasks.md，聚焦 brainstorming 未覆盖的技术盲区（异常分支、事务边界、回滚、兼容性、N+1、任务遗漏），不重问需求背景。
- **独立问答**：用户问、AI 答。问题有歧义时先追问澄清对象、类型分支（如简单/复杂分析）、视角（代码执行流/用户操作流）与深度，输出"问题理解卡"经你确认边界后再查资料，避免全库扫描、节约上下文；信息源按 docs → openspec → 按需读代码的顺序，回答标注出处，文档与代码不一致时明确指出。

纪律：访谈与问答中的优先用交互面板，不可用时在对话中提问，一次只问一个、给 2-4 个具体选项；每 3-4 问分批汇报，由用户决定继续或收尾。

## 内置能力与生命周期记录

新变更在归档前只需维护四份核心文档。提案定义验收标准，设计解释取舍，任务清单保存进度和验证，评审报告保存独立意见。归档时再生成 `archive.md`。已有规格和附件照常保留。

以下方法改编自 [Superpowers-ZH](https://github.com/jnMetaCode/superpowers-zh)（[MIT 许可](LICENSE-Superpowers-ZH)）。步骤直接写在对应的 SKILL.md 内，安装后无需访问上游目录。

| 内置方法 | 执行阶段 | 在同一 change 下留下的记录 |
| --- | --- | --- |
| brainstorming、writing-plans | plan | 对照 proposal.md 探索方案，将接口、任务和验收分别写入 design.md 和 tasks.md |
| executing-plans、test-driven-development、systematic-debugging | apply | tasks.md 关联任务、失败用例、实际改动和根因 |
| verification-before-completion | apply | tasks.md 按轮次记录版本、命令、实际结果和失败重试 |
| requesting-code-review | review | 独立评审范围与结论写入 review.md |
| receiving-code-review | review | 在 review.md 逐项记录证据、处理决定和复审结果 |

例如任务 1.1 对应 AC1，首次验证记为 V1。评审 R1 若发现边界问题 Q1，修复后将新证据 V2 追加到任务清单，独立复审 R2 引用 Q1 和 V2。旧结论保留供追溯。

内嵌步骤受项目规则约束。遇到影响验收的歧义先澄清，不自动建工作树、提交或合并。归档时按当前实际内容核对证据，旧变更可以直接引用原记录。上述检查由技能指导模型执行。

## 项目规则和检查

[AGENTS.md](AGENTS.md) 统一工作流程、架构、测试、事务与安全约束。[REVIEW.md](REVIEW.md) 定义只读评审标准。使用独立代理或未参与开发的独立会话；缺少独立复核时不能通过。

通用安装提供技能指引，不注册工具拦截。Claude 模式由 CLAUDE.md 导入 AGENTS.md，自动合并项目 .claude/settings.json。写前拒绝受保护路径，无活动变更的 Bash 操作请求确认（仅豁免四个精确的 Git 查询）。其他操作仍由原权限策略判断。写后检查按项目类型尝试 Maven 或 Gradle 编译，失败返回错误；跳过或编译成功均不能替代任务验证。

涉及行为变化时，plan 生成 `openspec/changes/<change-id>/specs/<capability>/spec.md` 并记录基线。archive 在验证和独立评审通过后自动同步到 `openspec/specs/<capability>/spec.md`，再移动变更。发现基线冲突时停止归档，核对差异后重新规划。初始化不会批量反推历史需求。

## 使用手册

- [点这里查看《使用手册》](./使用手册.md)

## 开源项目参考链接：

- <https://github.com/obra/superpowers>
- <https://github.com/studyzy/OpenSpec-cn>
- <https://github.com/anomalyco/opencode>
- <https://github.com/RobMitt/grill-me-skill>
- <https://github.com/jnMetaCode/superpowers-zh>

## License

MIT
