# Harness 项目规则

使用项目技能 harness-setup 初始化。主流程依次为 harness-propose、harness-plan、harness-apply、harness-review、harness-archive。
harness-grillme 和 harness-knowledge 仅按用户要求调用。每阶段在 openspec/changes/<change-id>/ 交接，按验收编号追溯。实现方法由模型自主选择。

- 开发前必须有 OpenSpec 变更，阅读 proposal.md、design.md、tasks.md，概括范围，仅执行已列任务。边界不清或规则冲突时暂停受影响工作并说明。
- 按需读取 openspec/specs/、docs/product/index.md、docs/architecture/{index,implicit-contracts}.md 和 docs/standards/{testing,database}.md。缺失时如实说明。
- 行为变化必须补测试，缺陷修复可行时补回归测试。每个里程碑执行检查，记录版本和结果。交付说明改动、验证与风险。
- 评审遵循 REVIEW.md。合并与归档前必须通过当前版本验证和独立评审。
- 禁止部署、推送和生产操作。不得擅自创建工作树、切换分支、提交、合并或清理用户改动。

## 受保护目录

禁止直接写入以下受保护路径。设计涉及这些路径时说明影响并交由团队按权限流程处理，不得绕过拦截。

- `src/main/resources/application*.yml`
- `src/main/resources/bootstrap*.yml`
- `src/main/resources/db/`
- `sql/`
- `deploy/`
- `infra/`
- `secrets/`

## 技术底线

遵守项目分层与测试规范。Controller 仅收发参数，不直连持久层。业务逻辑在 Service / Domain，Service 不依赖 Web 对象，DTO/VO 不作实体。
新增依赖在 design.md 说明理由。数据库、配置与高风险变更说明影响，写操作明确事务边界。
禁止无条件全表更新或删除，批量操作限定范围。SQL / Mapper 变更说明验证方式，检查索引、分页、条件和 N+1。
权限、Hooks 与 CI 按实际配置生效。
