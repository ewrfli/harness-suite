---
name: harness-setup
description: 初始化项目文档和 OpenSpec 工作空间
---

依据 .agents/harness-manifest.json 核对安装，报告缺失或定制项，不擅自重装。
仅启用 Claude 时核对 @AGENTS.md、技能副本、reviewer 和三项 Hooks。

自主了解技术栈、架构、业务约定、测试与约束。展示发现和待确认项，经确认后初始化：
- docs/architecture/index.md、architecture/implicit-contracts.md、product/index.md、
  standards/testing.md、standards/database.md、specs/api.md 和知识索引（均相对 docs/）。
- openspec/specs/、openspec/changes/ 和 openspec/changes/archive/。

沿用可用模板与项目规则，保留已有内容，未知信息标明待确认。
--auto 按检测结果自动补缺，--force 确认差异后更新指定文档，
--docs-only 跳过 OpenSpec，--help 仅显示帮助。
