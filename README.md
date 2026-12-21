# Harness Suite

Harness 管理流程、权限与交付物。模型根据项目上下文自主选择实现方法。

[安装与升级](#安装) · [使用手册](使用手册.md) · [项目规则和检查](#项目规则和检查)

## 理念

每条验收标准都能追溯到任务、改动和验证结果。独立评审通过后归档完整记录。

## 安装

默认安装项目级 `AGENTS.md`、`REVIEW.md`、`.agents/skills/` 下的 8 个技能及分发许可。加 `--claude` 同时安装 Claude Code 的规则入口、技能副本、reviewer 代理和三个 Hooks。两种模式均不改用户全局配置。安装与初始化分开，安装时不会生成 docs 或 openspec。

### 从业务项目根目录安装

需要 Git 和 Bash 或 PowerShell。安装需要 Python 3.6 或更高的 3.x 版本，建议新装时选择仍受支持的版本。安装脚本会查找 `python3`、`python`、`py -3` 和带版本号的命令（如 `python3.11`）。若提示缺少 Python，请从 [Python 官网](https://www.python.org/downloads/) 安装并加入 PATH，重新打开终端后重试。Claude 写后检查还需要 Bash。以下命令从远程 `lite` 分支安装。使用本地开发版时直接指定本仓库脚本的绝对路径。

```bash
# 通用模式
git clone --branch lite --depth 1 https://github.com/ewrfli/harness-suite .harness-suite-tmp && bash .harness-suite-tmp/install.sh --target "$PWD" && rm -rf .harness-suite-tmp

# 或同时启用 Claude Code
git clone --branch lite --depth 1 https://github.com/ewrfli/harness-suite .harness-suite-tmp && bash .harness-suite-tmp/install.sh --target "$PWD" --claude && rm -rf .harness-suite-tmp
```

PowerShell 在安装成功后才清理本次下载的目录。Claude 模式在 `-Target` 参数后追加 `-Claude`。

```powershell
git clone --branch lite --depth 1 https://github.com/ewrfli/harness-suite .harness-suite-tmp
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

升级仅移除所选平台清单中内容未改的三个旧专项 SKILL.md，预览显示 Remove。若保留定制的 harness-review，该平台暂不清理旧入口。定制版即使使用 --force 也保留，未登记文件不处理。

安装完成后，新开项目会话，按[使用手册](使用手册.md#调用技能)选择客户端并初始化项目。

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

## 项目规则和检查

[AGENTS.md](AGENTS.md) 统一工作流程、架构、测试、事务与安全约束。[REVIEW.md](REVIEW.md) 定义只读评审标准。使用独立代理或未参与开发的独立会话；缺少独立复核时不能通过。

通用安装提供技能指引，不注册工具拦截。Claude 模式由 CLAUDE.md 导入 AGENTS.md，自动合并项目 .claude/settings.json。写前拒绝受保护路径，无活动变更的 Bash 操作请求确认（仅豁免四个精确的 Git 查询）。其他操作仍由原权限策略判断。写后检查按项目类型尝试 Maven 或 Gradle 编译，失败返回错误；跳过或编译成功均不能替代任务验证。

## 开源项目参考

- <https://github.com/obra/superpowers>
- <https://github.com/studyzy/OpenSpec-cn>
- <https://github.com/anomalyco/opencode>
- <https://github.com/RobMitt/grill-me-skill>
- <https://github.com/jnMetaCode/superpowers-zh>

## License

MIT
