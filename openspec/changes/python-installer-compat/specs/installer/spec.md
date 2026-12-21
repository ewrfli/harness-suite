## ADDED Requirements

### Requirement: Python 解释器选择
安装入口 SHALL 在写入前选择可用的 Python 3.6+。
#### Scenario: 存在旧版和可用版本
- **WHEN** 首选命令版本过低
- **THEN** 使用可用版本安装并为 Claude 注册相同命令
#### Scenario: 无可用版本
- **WHEN** 所有候选均不可用
- **THEN** 提示安装 Python 和重试，非零退出且目标不变
