# 执行任务
- [x] M1 AC1 精简八个技能、规则与规范，检查交接
- [x] M2 AC2 合并评审，更新安装器和回归测试
- [x] M3 AC3 更新文档，运行全套测试和流程检查
## 执行与验证
起点 a437d0a4159d10125d728882f8ac03114932e85e，工作区干净。
V1 M1 AC1 精简技能与规则，python3 -B -m unittest discover -s tests -p test_workflow.py 三项通过。
V2 M2 AC2 合并评审，安装器按清单清理，新增升级和回滚测试。全套 22 通过，2 跳过。
V3 M3 AC1–3 同步文档与模板，python3 -m unittest discover -s tests 全套 22 通过，缺 pwsh 跳过 2。git diff --check 通过，规格 --prepare 成功。未实测模型端完整对话。
当前版本同起点，工作区文件 SHA256 见 version.txt。
V3 临时项目 git archive HEAD 安装后 --claude 升级，两平台均 11 → 8。
V4 AC2 Q1 保留定制评审依赖，补回归测试和说明。重跑 V3 全套 22 通过，2 跳过，diff 检查通过。
## 验收检查点
- [x] 当前版本验证通过
- [x] 独立评审通过
