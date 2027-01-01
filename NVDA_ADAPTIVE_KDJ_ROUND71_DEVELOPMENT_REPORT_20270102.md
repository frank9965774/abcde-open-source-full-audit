# Round71 开发报告（2027-01-02 北京时间，待独立审计，不自称 PASS）

处置 Round70 独立审计 hunt 新 P3x3 组（AUD-P3-1..3，见
NVDA_ADAPTIVE_KDJ_ROUND70_AUDIT_REPORT_20270101.md §3）。
基线 f01749c，预注册 3e3f5e7（代码改动前单独提交），
ENG 51a2170。只在本项目内工作，严格隔离：未接入/修改/依赖
NVDA V2、四版本、formal executor、supervisor、systemd、正式
DB；不连券商、不下单、不真钱、不付费、不买 API。holdout
3/13 count-only（未读内容、未看表现、未调参，2027-01-01
美股假日无新增）；P8 0/100 BLOCKED_HUMAN；真实滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。不上传 GitHub（协调者负责 Raw 核实）。

## 修复内容（与预注册逐项一致，无口径变更）

- AUD-P3-1（market_data/feed.py、market_data/bars.py）：
  NVDAFeed.__init__ 与 on_reconnect 共用 _has_source() 真值
  判定，falsy source（None/0/0.0/""/False/[]/{}/__bool__
  False）初始即 NO_SOURCE，消除初始 READY 假健康与
  reconnect 后不一致；__bool__ 抛异常/返回非 bool 时
  fail-closed NO_SOURCE 不崩溃。ReconnectPolicy.on_disconnect
  在写 events 前校验 reason 必须 str（空串/str 子类合法），
  非 str 具名 ValueError；经 feed 调用 state/events/attempt
  全不变。真值 source 与合法 reason 流程不变。
- AUD-P3-2（market_data/bars.py）：BarBuilder1m 新增
  _validate_forming() 单一守卫，两条完成路径共用——
  on_tick 在消费 tick 前（任何状态变更前）校验 forming
  bar 全 validate() + completed 必须 False + bucket 不早于
  forming start，失败具名 ValueError 且状态全不变（tick
  不消费、_last_ts 不推进、修复后同 tick 可重试）；
  flush_completed 由 volume-only 升级为同一全校验且在
  end_ms 运算前执行（篡改 start_ms 抛 ValueError 非
  TypeError）。篡改 volume inf/-inf/NaN/负数经下一分钟
  tick 不再 emit，同分钟负 volume 掩盖合并同样被挡。
  ticks 上界 MAX_TICKS=10**12：OHLCV.validate() 拒绝
  超界（10**400 具名 ValueError，aggregate/detect_gaps/
  quality_report 自动拒绝）；aggregate ticks 求和超界
  具名拒绝不截断，emit 的 bar 恒 validate 干净；builder
  ticks 达上界时合并 tick 计 invalid 不合并。
  ticks==MAX_TICKS 边界合法。
- AUD-P3-3（experiments/round61/chunked_tests.py）：
  _is_pytest_cmd 可执行名判定改为 basename（/ 与 \ 双
  切分）小写后正则
  ^(?:pytest|py\.test)(?:-?\d+(?:\.\d+)?)?(?:\.exe)?$，
  检出 PyTest.exe/PYTEST.EXE/pytest3/pytest3.13/pytest-3/
  pytest-3.13/pytest-2.7，注入 structured plugin 后
  stdout 伪造 summary 不可改 counts/class。exact-arg
  形式保留，echo pytest fail-closed 误拒为既有行为继续
  披露。非 pytest 命令 stdout_non_pytest 路径不变。

## 测试证据

- 定向 tests/test_round71.py 新增 53 项：未修复基线
  42 failed / 11 passed（3.24s，缺陷复现），修复后
  53 passed in 2.77s exit=0。含 7 种 exe 别名 symlink
  真实子进程 + atexit 伪造 "999 passed" 验证 counts=
  {failed:1} structured_ok。
- 相关回归（round71+70+69+market_data_l1+62_formal+63+
  64+64_integration+65+68_formal_supplement+69_formal）：
  454 passed in 27.98s exit=0。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程：2345 passed in 1127.41s (0:18:47)，real
  18m48.140s，EXIT=0（日志 experiments/round71/
  full_test.log；2292 基线 + 新增 53 = 2345 吻合）。
- 既有测试文件零变更、既有断言零修改（git diff tests
  validation 为空，ENG 仅新增 test_round71.py）。
- manifest55 独立复算 frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}；本轮改动文件
  与冻结清单交集为空。
- 密钥扫描本轮 diff 新增行：无 token/password/secret/
  api-key/private-key/credential/bearer 命中；隔离扫描：
  无券商/下单/systemd/supervisor/formal executor 接入。
- 脏文件 5 个 sha256 与预注册记录逐一一致，未碰未提交：
  ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
  BOOTSTRAP_EVIDENCE f1e42cb0…、label_replacement
  e0a81d13…、perf_attempt2.log dfedb073…。

## 残余披露（NOT VERIFIED / 已知残余）

- forming bar 被篡改后 builder fail-closed 抛 ValueError
  且不自动丢弃/修复，需调用方处置，不宣称自愈。
- MAX_TICKS=10**12 为 sanity bound 非物理实测上限。
- pytest 任意改名 exe（myrunner）按名不可检出；
  pytest-xdist/mypytest/pytestfoo 不检出（表征）；
  exact-arg fail-closed 误拒保留；内部 runner 固定
  -m pytest 故内部不可达。structured 记录进程内伪造、
  volume 极端量值 float 精度损失沿用历轮披露。
- 预注册/报告墙钟 NOT VERIFIED（提交图序可证）。
  真实滑点 n=0、P8 0/100、holdout 3/13 只计数未读。
  不宣称盈利/可部署。**NOT DEPLOYABLE**，待独立审计。
