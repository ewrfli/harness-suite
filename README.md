# Harness Suite

基于 OpenSpec 思想 + Superpowers 工作流的轻量级研发规约框架。

## 理念

**战略设计（OpenSpec）** + **战术执行（Superpowers）** = **高效的 AI 辅助开发**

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
| `--skip-superpowers` | 跳过 superpowers 安装检查 |
| `--force`            | 强制覆盖已有文件            |
| `--target <path>`    | 指定安装目标目录            |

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

这将创建完整的规约骨架，并检测安装 Superpowers。

### 2. 创建需求

```bash
/harness-propose 用户登录功能
```

### 3. 战略设计

```bash
/harness-plan user-login-20260409-01
```

调用 `superpowers:brainstorming` 进行深度设计探索，生成 design.md 和 tasks.md。

### 4. 执行实现

```bash
/harness-apply user-login-20260409-01
```

调用 `superpowers:implementing-plans` 按里程碑执行。

### 5. 并行评审

```bash
/harness-review user-login-20260409-01
```

并行执行多个 Review Skill：

- `superpowers:receive-code-review`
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

**对比grill-me和superpowers:brainstorming**

1. "拷问" vs "共建"的姿态不同 grill-me 的姿态是对抗性的——relentlessly interview，预设你的计划里有没想到的分支，主动追问到底。brainstorming 是协作性的——通过对话帮你把想法成型，还会主动给 2-3 个方案和推荐。前者像评审官，后者像架构搭档。
2. 核心区别一句话： brainstorming 是"从想法长出设计"的生成流程，grill-me 是"压力测试、挖未说出口的假设、走通决策树"的访谈纪律。

## 与 Superpowers 的关系

| 阶段 | 调用                                           | 作用         |
| -- | -------------------------------------------- | ---------- |
| 设计 | `superpowers:brainstorming`                  | 深度探索、权衡分析  |
| 执行 | `superpowers:implementing-plans`             | 计划执行、里程碑管理 |
| 验证 | `superpowers:verification-before-completion` | 里程碑检查      |
| 评审 | `superpowers:receive-code-review`            | 代码质量审查     |
| 提交 | `superpowers:requesting-code-review`         | 最终检查       |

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
