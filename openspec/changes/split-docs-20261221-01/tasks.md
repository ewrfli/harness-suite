# 任务

- [x] 1.1 AC1 精简 README，保留安装参数、升级风险、机制与许可，检查安装示例。
- [x] 1.2 AC2 重组手册，核对技能覆盖、双向链接、标题和格式。

- [x] 2.1 AC3 补充版本定位、安装示例与全量版说明范围，在临时目录验证 Bash 命令。
## 执行与验证

### V1（基线 a437d0a，main 工作区）

- 1.1 / AC1 README 集中维护安装与升级，移出客户端表和命令教程。Python 断言核对 Git、PowerShell、强制覆盖选项及许可入口通过。
- 1.2 / AC2 手册合并流程示例并按阶段组织操作。Python 读取 11 份 SKILL.md 的名称逐项匹配，检查相对链接、锚点及代码围栏，均通过。人工检查标题层级通过。
- git diff --check 通过。仅文档变更，未执行安装或运行时测试。

### V2（2.1 / AC3）

README 补充选版、理念和安装命令。git ls-remote 确认 main a437d0a、lite a300688 与本地一致。首次直接安装 lite 缺 LICENSE-Superpowers-ZH 失败。改为在临时克隆中从 origin/main 取该文件。将 URL 换成本地 file URI 后，Bash 两分支各两种模式试装均通过，核对技能数量、Claude 目录和临时目录清理。git diff --check 通过。未安装 PowerShell，未实测该脚本。

### V3（2.1 / AC3）

按 R2 建议补充本地 lite 缺许可时的安装指引，grep 核对提示，git diff --check 通过。
