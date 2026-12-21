## ADDED Requirements

### Requirement: 安装模式
安装器 SHALL 默认安装 AGENTS.md、REVIEW.md 和 .agents/skills/ 下的 11 个技能，仅显式选择 Claude 时增加其项目适配。
#### Scenario: 通用安装后添加 Claude
- **WHEN** 在同一项目再次使用 --claude 或 -Claude
- **THEN** 增加引用规则的 CLAUDE.md、技能副本、评审代理、三个 Hook，合并已有设置。

### Requirement: 保护项目定制
安装器 SHALL 预检输入，默认保留用户修改，预览不写文件。
#### Scenario: 遇到已定制技能
- **WHEN** 重新安装且未指定强制覆盖
- **THEN** 保留修改并列出冲突路径。
