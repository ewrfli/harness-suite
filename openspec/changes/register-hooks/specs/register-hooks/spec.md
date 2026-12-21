## ADDED Requirements

### Requirement: 自动注册项目 Hooks
系统 SHALL 自动注册项目 Hooks。

#### Scenario: 重装
- **WHEN** 再次安装 Harness
- **THEN** 保留用户配置，不重复注册三个 Hook

#### Scenario: 只有归档
- **WHEN** 仅有 archive 且执行非豁免命令
- **THEN** 请求确认
