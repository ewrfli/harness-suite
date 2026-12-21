# sync-specs

- [x] 定义增量格式与归档步骤并随两个安装器分发工具
- [x] 验证首次生成、更新、冲突保护和无增量兼容

## 验收检查点

- [x] 行为变更产生增量规格，归档自动同步正式规格。

## 执行与验证


第 1 轮，python3 -B -m unittest discover -s tests 全部 9 项通过，bash -n install.sh 和 git diff --check 通过。临时项目调用安装后的同步脚本，两个增量均生成正式规格。未在真实 Claude Code 会话运行归档。
