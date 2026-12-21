# 安装

基线为无既有安装规格。

## ADDED Requirements

### Requirement: 独立安装

两个分支的安装器 SHALL 仅使用当前分支资源，不依赖独立的上游许可文件。

#### Scenario: 在空项目安装

- WHEN 使用通用或 Claude 模式安装
- THEN 按版本安装 11 或 8 个技能，技能根目录不生成独立许可文件
