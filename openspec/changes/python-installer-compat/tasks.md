# 任务
- [ ] AC1–3 在 tests/test_install.py 增加隔离 PATH 回归，修改 install.sh、install.ps1、install.py、hooks/register.py，验证失败零写入和回退。
- [x] AC1–3 更新 README、使用手册、plan/archive 命令说明，执行语法和全量回归。
## 执行与验证

### V1 · cf50d1f
初始 git status 无差异。test_probe 先复现缺失 python3 时无指引。修改后 bash -n install.sh 和 git diff --check 通过，python3 -B -m unittest discover -s tests 共 23 项，21 通过，缺 pwsh 跳过 2 项。隔离 PATH 验证无解释器零写入、失败回退。macOS Python 3.9.6、3.11.12、3.13.18 Claude 安装和注册命令检查通过。3.6 仅语法检查，PowerShell 和 Windows 实测待补。未独立评审。

SHA-256

- README.md 1f120fea28f99b574ad08eae110f6f593d2d762607aee4607038362549f7ac92
- hooks/register.py ad429aeb294614a1c0def698b4cfd03afa7f93b285639ccfcbc62babd020be05
- install.ps1 181c86a32d96a05a596e9469cc3dd512626f319216c7c279232f16f8f541c52d
- install.py c2383243f7c58f84d8785aa2b3fea1b1a2e0ace3912fdf27e3729ac787f72446
- install.sh 9ae362b1e1dc080bc97391f0dd3a6e481108be6ad7112e631ecc0602871aaa42
- tests/test_install.py f3f3cda8411cfc1006827a0a0e35c731b030155e1a2978fae31d867db5a7fcc1
- workflow/archive/SKILL.md 5a190e4d1462abf161f1215c32505bf7887734f21c24fefb90e90c476a62eaec
- workflow/plan/SKILL.md 9e56ad1f017bc812707ce1265e8023b67f6afc35a3c69bb3498c2efcdf1d8f40
- 使用手册.md 12910e9e813b7291c900b7116c67a1931dbb7d1e3086b32461d8cccd748e7072
