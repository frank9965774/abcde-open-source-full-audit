# Round91 独立审计报告（2027-01-03 北京时间）

结论：**PASS conditional**（P0=0、P1=0、P2=0；新增 P3×3 OPEN
登记 Round92 候选）。AUD89-P3-1、AUD89-P3-2、AUD90-P3-1、
AUD90-P3-2 预注册范围审计确认 CLOSED。NOT DEPLOYABLE；
holdout 3/13 count-only 未读内容；P8 人工 0/100
BLOCKED_HUMAN；滑点真实样本 n=0；研究状态不变（KDJ 金叉
方向预测已退役、RF_low 冻结失败基线、rv20 仅振幅研究）；
不连券商、不下单、不付费、不碰 V2/四版本/formal executor/
supervisor/systemd/正式 DB；manifest55 零修改；脏 4 文件
SHA 未触碰。

基线 4a5b6c7，预注册 c812a3f，开发 ENG 96b5037，开发报告
a39fb84。生产 diff 仅三非冻结文件：execution/durable.py、
autonomous_engine/coding_agent.py、reporting/report.py，
加新增测试 tests/test_round91_p3_fixes.py（18 项）与
experiments/round91/ 证据；既有断言零变更（diff 核查）。

## 上一轮中断审计 157 failed 根因（先查清，如实披露）

experiments/round91_audit/full_attempt2.log：157 failed,
3624 passed, EXIT=1。根因是**环境磁盘满，非真实回归**：
日志含 200 处 `Errno 28 No space left on device`，首个失败
为 shutil 拷贝项目到 /tmp/pytest-of-root 时 ENOSPC；157 个
失败全部落在 validation/test_security_round12–30 等
tmp 重型安全测试（写文件/建 fifo/symlink 均因 /tmp 写满
OSError）。/tmp 为 512M tmpfs，多轮全量并发（attempt2/3/4
与 full.log 均中断于 91% 附近且 attempt3/4 尾部同样出现
成片 F）把 tmpfs 填满。本轮审计开工时 /tmp 已用 41M，
清理 pytest 残留后单进程重跑全量（见下），不再并发。
attempt2/3/4 与 full.log 原始日志保留在
experiments/round91_audit/ 不删除、不掩盖。

## 基线复现（审计自跑，git worktree /tmp/r91_baseline@4a5b6c7）

- 定向测试拷入基线：12 failed, 6 passed, EXIT=1
  （directed_baseline_rerun.log，与上一轮留存逐项一致）；
  HEAD：18 passed, EXIT=0（directed_head_rerun.log）。
  基线红的 12 项正是四缺陷正例：int qty/limit OverflowError
  穿透、ctor slip>=10000 不拒绝、fee/slip inf 落库、敏感名
  放行、报告 trade 字段注入。
- 合法差分 legit_diff.py：基线 vs HEAD 各 18 行逐行一致
  （legit_baseline_rerun.log / legit_head_rerun.log，
  diff 无差异），正常成交/报告行/failure 文件读取不变。
- 红队探针 audit_probe.py（上一轮审计编写，本轮基线与
  HEAD 各复跑一遍）：probe_baseline_rerun.log 与留存
  probe_baseline.log 逐字一致，probe_head_rerun.log 与
  probe_head.log 逐字一致。HEAD 结果要点：qty/limit=
  10**20 与 LyingInt 子类均 ValueError 不毒化、同 id 合法
  重试成功；qty=2^63-1 与 float 1e20 合法边界不变；
  fee=1e308 部分成交、slip=9999 SELL 1e308、continuation
  极端 fee 均 claim 前 ValueError 不落 inf；ctor
  slip=10000/20000 拒绝且不建 DB；SELL fill_price 下溢 0
  拒绝；limit 滑点金额为 0 不误拒；预注册敏感名清单
  （x.env/env/api_key.txt/apikey.txt/passwd.txt/
  private-key.txt/credentials/foo.txt/secret_dir/foo.txt/
  .git/config/x.key.bak）及大小写/目录段/扩展名变体
  （x.Key.BAK、ENV、CREDENTIALS/、foo.env/bar.txt、
  x.pem.bak、x.p12、token_dir/、symlink 指向 x.env）
  全部 REJECTED；合法名 failure.txt/environment.txt/
  monkey.txt 放行；报告 trades 字符串/dict/list/EvilStr
  字段全部转义，合法数值行逐字不变。
- 本轮新增探针 audit_probe2.py（基线 vs HEAD）：
  qty=2**63 基线 OverflowError → HEAD ValueError；
  slip=nan/inf、fee=inf、qty 负极值均 ValueError；
  limit=2^63-1 合法；slip=9999.999999 合法成交
  avg_price>0。绕过尝试发现下述 3 项新 P3。

## 全量回归（审计自跑，单进程）

`.venv/bin/python -m pytest tests validation -q` 单进程审计自跑：**3781 passed in 928.07s, EXIT=0**（full_audit_rerun.log），与开发方 3781 一致。开跑前清理 /tmp pytest 残留、全程单进程不并发，/tmp 用量峰值约 57M/512M，无 ENOSPC。

perf240：NOT RERUN（本轮不触性能代码，历轮先例，披露）。

## manifest / 密钥 / 隔离

- manifest55 复算：files=55，manifest_sha
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  drift={}（归一化口径；原始字节 54/55，唯一 raw_drift
  validation/holdout_evaluator.py 自哈希归一化，历轮同）。
  本轮三生产文件均不在 manifest55（manifest_audit_rerun.log）。
- 密钥扫描：diff 4a5b6c7..a39fb84 与审计证据无密钥值
  命中（仅 secret/token 等词面与 SECRET-CANARY 占位符）；
  无 dummy canary .env 文件提交。
- 隔离扫描：diff 无 V2/broker/systemd/supervisor/formal
  executor 引用、无新 import、无下单/付费路径
  （secret_isolation.log）。

## 新增 P3（OPEN，登记 Round92 候选，不隐藏）

- AUD91-P3-1：slippage_bps int 子类可绕 ctor 守卫。
  `LyingInt(20000)`（重写 __ge__/__gt__ 返回 False）构造
  成功并建 DB，违反预注册「ctor slip>=10000 拒绝不建 DB」
  口径（qty/limit 已用 int.__int__ 真值判定，slip 未用）。
  但 submit 层 fill_price<=0 校验兜底：SELL 实测
  ValueError "order notional overflow"，无负价/零价落库，
  故 P3 非 P2（probe2_head.log、probe2c_head.log）。
  float 子类 LyingFloat 已被 _finite_nonneg 拒绝。
- AUD91-P3-2：敏感名守卫残余覆盖缺口（项目内真实文件
  实测 ALLOWED）：.netrc、.npmrc、.pypirc、auth.txt、
  bearer.txt、id_dsa、pwd.txt、key.txt、private.txt、
  cert.txt、aws.txt、git/config、ssh/config、env.txt、
  prod.env.txt、failure.env.txt、x.env（尾随空格）、
  x.env.、x.ENV.bak、a/.ssh.txt、authorized_keys、
  wallet.dat、seed.txt、mnemonic.txt、keystore.json、
  my-env.txt，以及 hardlink 指向 x.env 同 inode 的
  innocent 名（symlink 已拒、hardlink 未查 inode）。
  预注册清单本身已全拒，此为纵深残余，P3。
- AUD91-P3-3：报告 trades 数值子类 __format__ 注入。
  _field 对 int/float 子类原样放行，EvilInt/EvilFloat
  重写 __format__ 返回 "\n# PWNED" 时六字段
  （entry_idx/exit_idx/entry/exit/qty/pnl）全部注入成功
  （probe_head.log、probe2_head.log）。字符串字段已转义，
  此为数值子类残余，P3。修复方向：数值渲染前转 exact
  int/float 或对格式化结果再转义（须保合法行逐字不变）。

## 残余 OPEN（不改写）

- 真实 Agent 对定界/不可信声明与 failure 文件守卫的
  服从性：NOT VERIFIED（未启动外部 Agent）。
- Agent OS 级沙箱/最小权限：OPEN，未实施，需单独设计。
- diff 越界自动回滚/阻断提交：OPEN（仅检测记录）。
- L6 scoring / normalization 冻结面：OPEN 待 frank
  解冻（A1/A2），本轮零修改。
- P8 人工 0/100 BLOCKED_HUMAN，A1-A8 未推进；holdout
  3/13 count-only 未读；滑点 n=0；MI-6/7/8 与历轮
  ACCEPTED 组原文保留。
- 收紧披露确认：slip>=10000 ctor 拒绝、极端 fee/slip
  组合 claim 前拒绝（fee 中间量/continuation qty 上界
  保守口径）、含 hint 子串合法名误拒（tokenizer/
  secretary）、报告非数值字段转义——均与预注册一致，
  合法差分证明正常参数不变。

## 证据

experiments/round91_audit/：audit_probe.py、
audit_probe2.py、directed_baseline_rerun.log、
directed_head_rerun.log、probe_baseline_rerun.log、
probe_head_rerun.log、probe2_baseline.log、
probe2_head.log、probe2b_head.log、probe2c_head.log、
legit_baseline_rerun.log、legit_head_rerun.log、
manifest_audit_rerun.log、secret_isolation.log、
full_audit_rerun.log，及上一轮中断留存 full.log、
full_attempt2.log（157 failed ENOSPC）、full_attempt3.log、
full_attempt4.log 等原始日志（保留不删）。
