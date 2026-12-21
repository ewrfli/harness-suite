# 执行任务

- [x] M1 T001–006 合并通用规则、评审规范和保护要求
- [x] M2 T007–013 标准化 11 个技能、独立评审入口与规格脚本路径
- [x] M3 T014–023 双平台安装入口、预览、清单保护、升级与失败恢复
- [x] M4 T024–028 初始化按安装模式检查，保护原有知识库
- [x] M6 T038–043 Claude 可选代理、权限检查、配置合并和技能一致性
- [x] M7 T044–054 安装与工作流回归、文档、平台示例和独立代码评审
- [ ] M7 平台实测余项：Windows 原生环境及四端完整工作流

## 验收检查点

- [x] AC01–05 默认通用安装，Claude 增量安装，反向升级不删资源
- [x] AC06–09 重装不重复注册，保留自定义内容，预览无写入
- [x] AC10 双入口布局一致，核对真实平台加载限制

## 执行与验证

基线 6ae758f。M5 及对应交接测试已按用户要求取消。

### V1

M1 规则及入口断言通过。M2 工作流和规格同步 6 项通过。M3 临时项目通用、增量和幂等安装验证通过。M4 检查初始化边界及文档模板。M6 相对路径保护、组合命令确认验证通过。M7 初轮 19 项通过，独立初审指出 Q1、Q2。

### V2

修复 Q1、Q2，新增技术规则保护、解释器切换和编译失败测试。macOS arm64、Python 3.9.6、PowerShell 7.7.1 下 python3 -B -m unittest discover -s tests 共 22 项通过，无跳过。通过 git archive 6ae758f 构建旧安装，原版和自定义规则升级均符合预期。独立复审通过，见 review.md。

### V3

整理辅助命令及模板说明。最终回归曾因分发许可缺失失败，核对基线摘要并补回原文件后全量重跑 22 项通过。bash -n 两个脚本、git diff --check 通过。隔离项目用 Codex app-server skills/list 发现 11 个技能，0 条错误。未实测 Windows 原生安装、其余客户端技能发现、四客户端端到端执行。未归档。

相对 6ae758f 的实现、测试和文档 SHA-256（不含变更工件）：

```text
b10d0efdf717914300248c95be706a9e2ac6a45207ae9a32a93fec91229bbf39  AGENTS.md
8887a7054405a71a45939b49a09bc38711035f699829d85d625f7164061b275f  CLAUDE.md
e1914da6c342496097cbf59a245927c1cb95a936de24131e74a10534b75a5001  README.md
766093cca6a270ba473b02564c0c4b0d27157256c36c9ebfea760f141b7f0ae3  REVIEW.md
f4f8e68a74845f7ec0aac872089c7ea8cc42a9b6c430f5ce762ea423cac71350  agents/reviewer.md
d4bf9ad0a97d63b2b335837eb5e43e63be5cc796a51b73b92d0709f99a0c3c20  docs_template/README.md
e23beb63f52082adcb417949d52f6ac72f1fe6a2842220f4957160d8ce385b66  hooks/ensure_change_context.py
e9a9c3bb9d4947d3b63207b2af785e9f3090522b6205ed11ebe824892502a1f7  hooks/guard_write.py
cc34e6285afe12f5c4ec6416d93fbe17d3db218f5a2e042a1900f3a7667f7f9d  hooks/register.py
648261cceee8474540814480900650107e9038c374d78594d02e791f5cbc5bdf  hooks/run_checks.sh
6ded79c68e8b13e9f0720cb44ef6e0ba6e3d3eea07a658377fa5154cc6a338a3  install.ps1
732c89ddaeaac647e04c3ad1ec2e186373ace6157e6f00d8c2f550e3f8073efc  install.py
9cae1cad31a67f23ab68b088720c91ac64cb0f887acc13eff8add54b3d071c61  install.sh
f83f151ca44d676661ea0c65f98b62f45f72172d40303f0d322e07378f5633e7  legacy-hashes.json
c6dd6c504ea5e10fd3f95ee7cf2b36784c53c70660ab70d8bc7b563917fd9fc5  review-skills/prepare-review/SKILL.md
6f9c51236c886db3ccebe33dc5d7b110360fd3032e08fa746027ff4ada435def  review-skills/spring-architecture-review/SKILL.md
0b54a5985f18c4341e95381a024f458d9f77f1037c3996478b0a034f06402952  review-skills/sql-risk-review/SKILL.md
cedb60e2139ca07428c0d832add95d4b5f17c63360389040cf4d16f929ca5535  setup/SKILL.md
e8d3eeb7d6bb891586a2f41375d066f05d69df7e0524ffda48d2aca1d50bc662  tests/test_install.py
a94447f8739bf802ef5b4a178490dbaec152ac9f85ca7a5025bc4c311e7070d0  tests/test_platforms.py
e7da137b758b78ed08815e83e3c1392f8e15a0e469066dd8d9c5c631b654ce6c  workflow/archive/SKILL.md
985ed97ff1f68f3bdbed844c7cdad2b1b3b219747ce5eca5ce7f732ff6fc9426  workflow/grillme/SKILL.md
ae2efc2a151112a5a1d9198f7af192bb31eaf4745e1fb2a8c774c2ef42f08669  workflow/knowledge/SKILL.md
401626290990bae9693dd6387285edee32d7e2db199f0f51ba181ef28d27f8de  workflow/plan/SKILL.md
f79987e46117edae2f2c6a75a088aa09c8cc748e50e78aca6c85af2e5345352d  workflow/propose/SKILL.md
8f02e949dad73262299b92b89aaf433e761b46bb3eb05b33e41079e5a00fb27f  workflow/review/SKILL.md
f6df25c454449d96ed607b953b63f75dab9fb86cabd88815593c0f66c61a8241  使用手册.md
```
