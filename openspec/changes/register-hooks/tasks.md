# register-hooks

- [x] 注册 Hooks 并验证新装、重装和已有配置
- [x] 排除 archive 并测试混合目录

## 验收检查点

- [x] 两个安装器自动注册现有三个 Hooks，archive 不计入活动变更。

## 执行与验证


第 1 轮，python3 -B -m unittest discover -s tests 全部 9 项通过，bash -n install.sh 和 git diff --check 通过。macOS 上 Bash 与 PowerShell 7.7.1 实装、重装并调用注册的 PreToolUse 命令通过。未验证 Windows 和 Claude Code 实际事件分发。
