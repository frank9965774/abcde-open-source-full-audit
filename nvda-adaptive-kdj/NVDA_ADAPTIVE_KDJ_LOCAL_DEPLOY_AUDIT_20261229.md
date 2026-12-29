# LOCAL-DEPLOY 独立审计报告（2026-12-29 17:41 CST 轮次）

审计对象：提交 `b1c0657`（本地电脑部署准备）。逐文件审
`deployment/*.py`、`deploy/*`（含 systemd 单元，只读审计、未安装/
未启用）、`database/store.py` 改动、`tests/test_deployment.py`、
`docs/LOCAL_DEPLOYMENT_MIGRATION.md`、
`NVDA_ADAPTIVE_KDJ_LOCAL_DEPLOYMENT_REPORT_20261229.md`。
结论：**无 P0；发现并修复 P1 若干（见下）；策略维持 NOT DEPLOYABLE**，
本轮不改变任何策略/实验结论。未实际迁移、不连券商、不下单。
审计期间并发提交 `911d0a8`（ENG-CLOSEOUT reliability）落盘，与本轮
改动文件无重叠；其提交信息中的 286 tests 当时包含了本轮未提交的
新增测试，本轮提交后该数字才在已提交树上成立（如实披露）。

## Holdout 积累（本轮先跑）
`.venv/bin/python -m validation.fetch_holdout` 输出要点：
`today_et=20261229`、`written_new_days=[]`、20261228 因
`cutoff/incomplete/current-day` 跳过（390 根）、
`holdout_days_accumulated=0`（0/13）、
`evaluation_status=NOT_EVALUATED_ACCUMULATION_ONLY`。
未查看任何 holdout 表现，未做 E1-E25 评估（未满 13 日+主组 n>=30）。

## 实测证据
- 指纹亲自复算：`python -m deployment fingerprint` →
  input_sha256 `ed6cf5cb…905d1f`、390 根、金叉 104/死叉 103、
  fingerprint `5000f05afffda7c5c3dbd8c5a88b7f2ca4b9754866f4e27e72dd5c573c883120`，
  与钉值逐字一致，钉值真实可复算。
- 备份/恢复往返探针（/tmp 临时目录、holdout 源隔离为空目录，
  不碰真实数据）：config 文件逐字恢复、SQLite 在线快照恢复后
  `integrity_check=ok` 且数据行在；同尺寸篡改被 SHA256 拒绝。
- 272 tests 声称核实：b1c0657 时点 `pytest tests -q` = **217 passed**，
  `pytest tests validation -q` = **272 passed**。即 272 是
  tests+validation 口径，报告/队列未标口径（P1 诚实披露，本轮更正）。
  本轮修复后：tests **231 passed**、tests+validation **286 passed**
  （含并发 911d0a8 的 reliability 5 个 + 本轮新增部署测试 9 个）。

## P1 发现与修复（探针先复现、修复后回归测试覆盖）
1. **顶层子目录符号链接泄漏**：`config -> /tmp/outside` 时备份把
   数据家外文件打进 zip（探针读到 OUTSIDE 内容）。修复：`_collect`
   拒绝 config/data/db 本身及 holdout 目录为符号链接。
2. **恢复部分破坏**：目标 `data/` 为符号链接时，force 恢复先替换
   `config/` 后才在 `rmtree(data)` 失败，留下半恢复状态。修复：
   换入前预检全部目标子目录非符号链接；旧子目录先改名暂存、
   异常回滚；目标子目录是普通文件时无 `--force` 拒绝（此前不计入
   existing 会被静默删除）。
3. **Layout 护栏可绕过**：直接 `Layout(home=Path("/"))` 不走
   `resolve()` 校验，force 恢复会对 `/config` 等执行 rmtree。
   修复：校验移入 `__post_init__`（禁用词/过宽/用户主目录/项目根
   或其祖先一律拒绝）；同时允许文档示例的 Windows 盘符根具名目录
   `D:\AdaptiveKDJ`（原 `<3 parts` 规则会拒绝该示例，自相矛盾）。
4. **Store env 过宽放行**：`ADAPTIVE_KDJ_HOME=/` 时 `_guard_path`
   放行 `/etc/...`。修复：与 Layout 相同的过宽规则，env 过宽直接拒绝。
5. **归档完整性歧义**：非规范路径 `data/./a.txt`（与 `data/a.txt`
   同目标、后写覆盖）、`data/../config/evil.txt`（跨子目录写入）、
   重复 zip 成员（manifest 只列一次、其他解压工具可能取第一份）
   此前均能通过校验。修复：一律拒绝非规范段（空/`.`/`..`）、
   重复 zip 成员、manifest 条目类型异常；声明大小与中央目录实际
   大小解压前核对 + 流式限读，声明造假不能迫使大内存解压。
6. **残缺备份残留**：备份中途失败（如遇符号链接）留下无 manifest
   的半成品 zip。修复：失败删除 dest。
7. **指纹只打印不比对**：install 脚本打印 fingerprint 但不与钉值
   比对，漂移也能装成功。修复：钉值入代码，CLI 不一致退出码 1，
   install.sh/ps1 随之失败；输出新增 `pinned_match`。
8. **Windows 定时任务引号注入**：`register-windows-task.ps1` 把
   `$home_`/`$py` 直接拼进单引号 `-Command` 字符串，路径含撇号
   （如用户名 O'Brien）或构造的 env 可突破为任意 PowerShell。
   修复：`ConvertTo-PsLiteral` 单引号加倍转义。**仍 NOT VERIFIED**
   （无真 Windows 机器），三个 .ps1 与手册已明确标注。
9. **272 口径未披露**：见上，本轮在状态/日报/队列/本文更正为
   tests 217 / tests+validation 272（b1c0657 时点）。

## P2 / 披露（记录不修或顺带修）
- 恢复跨子目录换入非原子：异常可回滚，断电中途仍可能新旧混合；
  备份 zip 为事实源，重新 `--force` 恢复。已写入代码 docstring 与手册。
- manifest 未签名、整体伪造可通过：原报告已披露，维持。
- `envcheck` 的 broker 项是构造性结论非实测探针：新增
  `"verified": false` 字段明示。
- `rotate_logs` 参数无校验：已加 keep>=1/max_bytes>=0。
- `.gitattributes` 未钉 `.sh/.service/.timer/.conf` 的 LF，Windows
  autocrlf 可能弄坏 install.sh：已补。
- install 脚本 `pip install --upgrade pip` 未钉版、无哈希锁定；
  Python 只要求 >=3.11 而非强制 3.13（指纹钉值兜底漂移）。记录。
- systemd 单元只读审计：user 单元、timer Persistent 补跑、
  ExecStart 仅 check/fetch_holdout/rotate/backup，无券商/下单命令；
  service 无 [Install]（由 timer 拉起）合理；未安装、未启用。
- 密钥扫描：deployment/deploy/store/测试/手册无硬编码密钥，
  命中均为禁用词表与"不连券商"注释。占位/假实现扫描：无。
- holdout 快照随备份导出 `data/holdout-export/`、恢复后手动拷回：
  原设计已披露，维持；本轮未查看 holdout 内容。

## 未完成 / 阻塞（不变）
- P8 人工标注 BLOCKED_HUMAN（human_label 全空，未代填）。
- UNIFIED-SIGPURIFY-SLIP E21-E25：holdout 0/13，未评估；滑点两池
  n=0 INSUFFICIENT_DATA。
- LOCAL-DEPLOY：未实际迁移，等 frank 买电脑后按硬件定方案、单活切换；
  Windows 原生 NOT VERIFIED。
- SIGPURIFY 冻结协议（sha 63c2c25d 开头）本轮未触碰。
- 结论：**NOT DEPLOYABLE**，无下单，隔离完整。
