# Harness Suite

Harness Suite 用 OpenSpec 保存需求从提出到归档的完整记录。两个版本都能从验收标准追溯到设计、开发任务、代码改动、验证结果和独立评审意见。

[安装与升级](#安装) · [使用手册](使用手册.md) · [项目规则和检查](#项目规则和检查)

## 如何选择版本

### 全量版（`main` 分支，11 个技能）

适合希望统一开发步骤，或当前模型在任务拆解、实现和验证时容易遗漏关键步骤的团队。全量版有两个目标。

1. **规范从需求到开发交付的流程**。将提案、设计、执行、验证和评审文档保存在同一变更目录，归档后仍可查阅整个需求生命周期。
2. **帮助模型更稳定地完成开发任务**。当模型独立规划或检查的能力有限时，技能通过明确的操作步骤、检查项和专项评审，引导模型比较方案、分步实现并验证结果。

全量版已内置所需的 Superpowers 工作方法，无需另装插件。

### 精简版（`lite` 分支，8 个技能）

适合希望明确交付标准，让模型根据项目上下文自主选择实现方法的团队。精简版保留主流程和两个辅助技能，省去三个专项评审技能。详见 [lite 分支说明](https://github.com/ewrfli/harness-suite/blob/lite/README.md)。

**设计理念**

> 少规定过程，多定义结果。<br>
> 少指导思考，多提供上下文。<br>
> 用流程保证可追溯性，用工具保证硬约束，让模型发挥自身能力。

## 安装

默认安装项目级 `AGENTS.md`、`REVIEW.md`、`.agents/skills/` 下的所选版本技能及分发许可。加 `--claude` 同时安装 Claude Code 的规则入口、技能副本、reviewer 代理和三个 Hooks。两种模式均不改用户全局配置。安装与初始化分开，安装时不会生成 docs 或 openspec。

### 从业务项目根目录安装

需要 Git 和 Bash 或 PowerShell。安装需要 Python 3.6 或更高的 3.x 版本，建议新装时选择仍受支持的版本。安装脚本会查找 `python3`、`python`、`py -3` 和带版本号的命令（如 `python3.11`）。若提示缺少 Python，请从 [Python 官网](https://www.python.org/downloads/) 安装并加入 PATH，重新打开终端后重试。Claude 写后检查还需要 Bash。

在业务项目根目录按分支和终端选择一条安装命令。每个版本都支持通用模式和 Claude Code 模式。

#### Bash 安装全量版（main）

```bash
# 通用模式
git clone --branch main --depth 1 https://github.com/ewrfli/harness-suite .harness-suite-tmp && bash .harness-suite-tmp/install.sh --target "$PWD" && rm -rf .harness-suite-tmp

# 或同时启用 Claude Code
git clone --branch main --depth 1 https://github.com/ewrfli/harness-suite .harness-suite-tmp && bash .harness-suite-tmp/install.sh --target "$PWD" --claude && rm -rf .harness-suite-tmp
```

#### Bash 安装精简版（lite）

当前 `lite` 安装器依赖分支中缺失的 `LICENSE-Superpowers-ZH`。下面的 Bash 和 PowerShell 命令从 `main` 补齐临时目录中的许可文件，技能和安装脚本仍使用 `lite` 版本。

通用模式直接运行以下命令。启用 Claude Code 时，在 `--target "$PWD"` 后加 `--claude`。

```bash
git clone --branch lite --depth 1 --no-single-branch https://github.com/ewrfli/harness-suite .harness-suite-tmp &&
git -C .harness-suite-tmp checkout origin/main -- LICENSE-Superpowers-ZH &&
bash .harness-suite-tmp/install.sh --target "$PWD" &&
rm -rf .harness-suite-tmp
```

#### PowerShell 安装两个版本之一

将 `$branch` 设为 `"main"`（全量版）或 `"lite"`（精简版）。PowerShell 在安装成功后才清理本次下载的目录。Claude 模式在 `-Target` 参数后追加 `-Claude`。

```powershell
$branch = "main"
git clone --branch $branch --depth 1 --no-single-branch https://github.com/ewrfli/harness-suite .harness-suite-tmp
if ($LASTEXITCODE -ne 0) { throw "Clone failed" }
if ($branch -eq "lite") {
    git -C .harness-suite-tmp checkout origin/main -- LICENSE-Superpowers-ZH
    if ($LASTEXITCODE -ne 0) { throw "License checkout failed" }
}
powershell -NoProfile -ExecutionPolicy Bypass -File .harness-suite-tmp\install.ps1 -Target (Get-Location).Path
if ($LASTEXITCODE -ne 0) { throw "Install failed" }
Remove-Item -LiteralPath .harness-suite-tmp -Recurse -Force
```

### 本地安装与升级

本地安装需要完整的源码目录。如果本地 `lite` 源码缺少 `LICENSE-Superpowers-ZH`，请使用上方的 Git 安装命令。

```bash
bash /path/to/harness-suite/install.sh --dry-run
bash /path/to/harness-suite/install.sh --target "$PWD"
bash /path/to/harness-suite/install.sh --target "$PWD" --claude
```

```powershell
& C:\path\to\harness-suite\install.ps1 -Target (Get-Location).Path
& C:\path\to\harness-suite\install.ps1 -Target (Get-Location).Path -Claude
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

安装完成后，请按[使用手册](使用手册.md)在客户端中初始化项目。

## 目录结构（全量版源码）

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

## 全量版的内置方法与生命周期记录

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

## 参考项目

- <https://github.com/obra/superpowers>
- <https://github.com/studyzy/OpenSpec-cn>
- <https://github.com/anomalyco/opencode>
- <https://github.com/RobMitt/grill-me-skill>
- <https://github.com/jnMetaCode/superpowers-zh>

## License

[MIT](LICENSE)
