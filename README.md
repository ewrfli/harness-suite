# Harness Suite

用 OpenSpec 保存需求、设计、实现、验证和评审记录。Harness 已内置所需的 Superpowers 工作方法，无需另装插件。

## 理念

每条验收标准都能追溯到任务、改动和验证结果。独立评审通过后归档完整记录。

## 安装

### 一键安装

如果你的仓库在私域 Git 上，推荐直接用 `git clone` 拉取仓库后执行本地安装脚本，这样不会遇到 `archive` 下载到 HTML 页而报错的问题。

```bash
git clone --branch main --depth 1 "https://github.com/ewrfli/harness-suite" ".harness-suite-tmp" && bash ".harness-suite-tmp/install.sh" --target "$(pwd)" && rm -rf ".harness-suite-tmp"
```

如果你的私域 Git 需要登录或 Token，把仓库地址替换成你自己的可访问地址即可。

或 PowerShell（Windows）：

```powershell
git clone --branch main --depth 1 "https://github.com/ewrfli/harness-suite" ".harness-suite-tmp"; powershell -ExecutionPolicy Bypass -File ".harness-suite-tmp\install.ps1" -Target (Get-Location); Remove-Item -Recurse -Force ".harness-suite-tmp"
```

### 参数

| 参数                   | 说明                  |
| -------------------- | ------------------- |
| `--skip-superpowers` | 兼容旧脚本，和 PowerShell 的 `-SkipSuperpowers` 一样不影响内置能力 |
| `--force`            | 强制覆盖已有文件            |
| `--target <path>`    | 指定安装目标目录            |

### 升级已有项目

重新运行安装器会更新技能，默认保留已有的 `CLAUDE.md`。若其中还有外部技能调用表或要求分别写入 `implementation.md` 和 `verification.md` 的旧规则，请将该段替换为本仓库 [内置工作流程](CLAUDE.md#内置工作流程)，保留项目自定义规则。旧变更缺少验证或评审记录时，按实际证据补录或重新执行。

### 安装后

1. 重启 Claude Code 会话使 commands 生效
2. 执行 `/harness-setup` 初始化项目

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
├── CLAUDE.md                  # 技术规约
└── REVIEW.md                  # 评审标准
```

## 快速开始

### 1. 初始化

```bash
# 在项目根目录执行
/harness-setup
```

这将创建项目规约骨架。

### 2. 创建需求

```bash
/harness-propose 用户登录功能
```

### 3. 战略设计

```bash
/harness-plan user-login-20260409-01
```

对照代码和验收标准比较方案，生成 design.md 和 tasks.md。

### 4. 执行实现

```bash
/harness-apply user-login-20260409-01
```

按里程碑实施，直接在 `tasks.md` 中记录本轮改动与实际检查结果。

### 5. 并行评审

```bash
/harness-review user-login-20260409-01
```

请求独立评审，并按改动范围执行专项检查。

- `reviewer`（只读主评审）
- `prepare-review`
- `spring-architecture-review`
- `sql-risk-review`

### 6. 归档

```bash
/harness-archive user-login-20260409-01
```

归档到 `openspec/changes/archive/`。

### 7. 知识管理

```bash
/harness-knowledge              查看所有知识
/harness-knowledge add          添加新知识
/harness-knowledge edit <id>    编辑知识
/harness-knowledge clean        清理过时知识
```

在 **apply** 和 **review** 阶段会自动捕获隐性知识，也支持手动添加。

### 8. 访谈式拷问（辅助命令）

`/harness-grillme` 是手动辅助命令，不在主流程内、不会被自动触发，用于在关键节点压力测试已有工件：

```bash
/harness-grillme <change-id>   # 带 change-id：自动推断拷问 proposal 还是 design/tasks
/harness-grillme               # 不带参数：项目 docs / 代码纯问答，不改文件
```

- **propose 之后**：通读 proposal.md，由 AI 自选最弱点（目标不可度量、非目标缺失、验收标准无法验证等）逐个弹窗拷问，确认后只补空白、不改手写原文。
- **plan 之后**：通读 design.md / tasks.md，聚焦 brainstorming 未覆盖的技术盲区（异常分支、事务边界、回滚、兼容性、N+1、任务遗漏），不重问需求背景。
- **独立问答**：用户问、AI 答。问题有歧义时先用弹窗追问澄清对象、类型分支（如简单/复杂分析）、视角（代码执行流/用户操作流）与深度，输出"问题理解卡"经你确认边界后再查资料，避免全库扫描、节约上下文；信息源按 docs → openspec → 按需读代码的顺序，回答标注出处，文档与代码不一致时明确指出。

纪律：访谈与问答中的每个问题都强制走弹窗、一次只问一个、给 2-4 个具体选项；每 3-4 问分批汇报，由用户决定继续或收尾。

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

## 核心规约

- **AGENTS.md** - 定义代理行为规范和工作流程
- **CLAUDE.md** - 定义技术规约（分层、测试、事务等）
- **REVIEW\.md** - 定义评审标准和检查项

## Hooks 配置

将 hooks 集成到 `settings.json`：

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [{
          "type": "command",
          "command": "python3 .claude/hooks/guard_write.py"
        }]
      },
      {
        "matcher": "Bash",
        "hooks": [{
          "type": "command",
          "command": "python3 .claude/hooks/ensure_change_context.py"
        }]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [{
          "type": "command",
          "command": "bash .claude/hooks/run_checks.sh"
        }]
      }
    ]
  }
}
```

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

### Hooks 与规格同步

安装需要 Python 3（Windows 使用 `python`，其他平台使用 `python3`）和 Bash。两个安装器自动合并项目的 `.claude/settings.json`，注册写保护、Bash 变更上下文检查和写后检查。只有归档目录时，非豁免 Bash 命令会请求确认。

涉及行为变化时，plan 生成 `openspec/changes/<change-id>/specs/<capability>/spec.md` 并记录基线。archive 在验证和独立评审通过后自动同步到 `openspec/specs/<capability>/spec.md`，再移动变更。发现基线冲突时停止归档，核对差异后重新规划。初始化不会批量反推历史需求。
