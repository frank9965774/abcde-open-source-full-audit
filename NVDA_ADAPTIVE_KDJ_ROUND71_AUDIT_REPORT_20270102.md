# Round71 独立审计报告（2027-01-02 北京时间）

结论：**PASS conditional**。无新 P0/P1/P2；hunt 新 P3x2 组
（AUD71-P3-1/2，下轮处置，不阻断本轮）。Round70 审计
hunt P3x3 组（AUD-P3-1..3）逐项真修复、与预注册语义
一致。**NOT DEPLOYABLE**；本结论不等于可部署/可实盘。
不上传 GitHub（协调者统一上传核实 Raw）。

审计对象：基线 f01749c，预注册 3e3f5e7（提交图序在 ENG
之前，墙钟 NOT VERIFIED 沿用历轮口径），ENG 51a2170，
开发报告 cf9dbc6。只在本项目内工作，严格隔离：未接入/
修改/依赖 NVDA V2、四版本、formal executor、supervisor、
systemd、正式 DB；不连券商、不下单、不真钱、不付费。
holdout 3/13 count-only（未读内容、未看表现、未调参）；
P8 0/100 BLOCKED_HUMAN；真实滑点 n=0 INSUFFICIENT_DATA
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL。

## 1. 修复核对（diff 基线..ENG 独立审查）

ENG 改动 6 文件：market_data/feed.py、market_data/bars.py、
experiments/round61/chunked_tests.py、新增
tests/test_round71.py、预注册、full_test.log。与冻结
manifest55 清单交集为空（审计复算）。无占位/假实现/
未来函数；三组修复均为真实判定逻辑，非测试特判。

- AUD-P3-1：__init__/on_reconnect 共用 _has_source()，
  bool() 异常（含 __bool__ 抛错/返回非 bool、__len__
  抛错）fail-closed NO_SOURCE。审计探针 19 种 falsy
  source（None/0/0.0/""/False/[]/{}/()/set()/Decimal(0)/
  Fraction(0)/__bool__ False/抛错/返回 1/返回 "yes"/
  __len__ 0/抛错/b""/bytearray()）初始与 reconnect 后
  均 NO_SOURCE；7 种真值 source 均 READY；source 动态
  翻转后 reconnect 状态随之正确。reason 非 str 10 种
  （123/None/bytes/list/dict/bool/float/bytearray/
  Decimal/object）经 feed 与 ReconnectPolicy 直调均具名
  ValueError，feed state/events/attempt 全不变、delay
  不消费（坏 reason 后合法 disconnect delay 仍 1.0）；
  空串/str 子类/10 万字符/中文 reason 合法流程不变；
  坏 ts+坏 reason 仍 ValueError 且状态不变。
- AUD-P3-2：_validate_forming() 单一守卫两路径共用。
  审计探针 32 种 forming 篡改（volume inf/-inf/NaN/负/
  str/None/bool、open inf/NaN/0/负/bool、high/low 矛盾、
  close NaN、start_ms 错位/str/None/bool/未来对齐、
  ticks 负/1.5/bool/str/MAX+1/10**400/None、completed
  True/1/0/str/None）经下一分钟 tick 均具名 ValueError、
  stats/_last_ts/completed 全不变、修复后同一 tick 重试
  接受且 emit bar validate 干净；flush 路径同守卫
  （未来对齐 start 未到期 flush 返回 [] 不 emit，表征
  正确）；同分钟负/inf/NaN volume 掩盖合并被挡。
  invalid/out-of-order/duplicate tick 在篡改 forming 下
  按预注册顺序先计数不抛错，随后合法 tick 抛错。
  MAX_TICKS=10**12：ticks==MAX 合法、MAX+1/10**400/
  负/bool/float 拒绝；aggregate ticks 求和 ==MAX 产出
  validate 干净、>MAX 具名拒绝、3x10**400 拒绝、不完整
  组 withheld 不 emit、非 completed 极端 ticks 仍被
  validate 拒绝；detect_gaps/quality_report 极端 ticks
  拒绝；builder ticks==MAX 同分钟 tick 计 invalid 不
  合并且 _last_ts 不推进、下一分钟正常 emit，
  MAX-1 合并至 MAX。合法 tick 流行为不变。
- AUD-P3-3：_is_pytest_cmd 正则与预注册逐字一致。
  审计以 fake 可执行文件经 _run_once 实测 17 种应检出
  名（PyTest.exe/PYTEST.EXE/pytest3/pytest3.13/pytest-3/
  pytest-3.13/pytest-2.7/pytest/py.test/PYTEST3/pytest03/
  pytest-0/py.test3/py.test-3.13/pytest3.13.exe/
  pytest-3.13.exe/子目录 pytest3）全部检出：
  counts={}、structured_invalid，stdout 伪造
  "999 passed" 不可改 counts；Windows 路径串
  C:\tools\pytest-3.13.exe 检出；Path 型 argv0 检出；
  真实 pytest 经 PyTest.exe/pytest-3.13 symlink 运行
  失败测试+atexit 伪造 summary，counts={failed:1}
  structured_ok。12 种不应检出名（pytest-xdist/
  mypytest/pytestfoo/myrunner/pytest_3/pytest.3/
  pytest.exe.exe/pytest-/pytest-3./pytest..exe 及下述
  三段版本）走 stdout_non_pytest；exact-arg 保留，
  echo pytest 仍 fail-closed structured_invalid（既有
  披露）；非 pytest 命令路径不变。

## 2. 审计探针（自写，/tmp 不提交）

探针 194 项，同一脚本在基线 worktree（f01749c）与
修复版各跑一遍：基线 54/194 通过（140 失败，缺陷类
全面复现，含基线 on_reconnect 对 __bool__ 抛错 source
直接 RuntimeError 崩溃），修复版 183/194 通过。修复版
11 项失败全部归新 P3（见 §3：_cur 非 OHLCV 10 项 +
bytes argv0 1 项）；三段版本别名 2 项在探针中按
"未检出"表征通过、定级并入 AUD71-P3-2。表征项（非
缺陷/已披露边界）：__bool__ 抛 KeyboardInterrupt 时
BaseException 不被吞、向上传播；NO_SOURCE 下 on_tick
仍进 builder（既有语义，预注册明示不改）；forming
start 被篡改为过去对齐值/OHLC 篡改为其他合法值时
emit 篡改值（内部状态篡改固有残余，无法自证）；
ticks 为 EvilInt(int) 子类且 __gt__/__lt__ 说谎时
validate 被绕（进程内恶意子类残余，同 structured
记录进程内伪造口径）；exe 名带尾随空格未检出
（任意改名残余类）；flush 未到期+未来 start 返回 []。

## 3. 新发现分级

- P0/P1/P2：无。
- AUD71-P3-1（新）：builder._cur 被整体替换为非 OHLCV
  对象（dict/object/str/int/list）时，on_tick 与
  flush_completed 抛 AttributeError（'dict' object has
  no attribute 'validate'）而非具名 ValueError。仍
  fail-closed：不 emit、stats/_last_ts/completed 不变；
  仅异常类型与 Round70 P3-c 以来的 ValueError 纪律
  不一致，且需深层内部状态篡改，内部调用方不可达，
  故 P3。下轮 _validate_forming 先 isinstance(OHLCV)
  校验即可。
- AUD71-P3-2（新）：pytest exe 检出残余两形——
  (a) 三段版本别名 pytest3.13.1 / pytest-3.13.1 未检出
  （预注册正则只允许一段 minor，属预注册范围外残余，
  但同 AUD-P3-3 伪造类：fake exe 实测 counts=
  {passed:999}、stdout_non_pytest）；(b) bytes 型
  argv0（b'/path/pytest3'，subprocess 合法入参）未检出，
  str(cmd[0]) 使 basename 匹配失效，stdout 可伪造。
  内部 runner 固定 -m pytest，两形内部均不可达，故
  P3。下轮正则扩 (?:\.\d+)* 并对 argv0 做 os.fsdecode
  归一即可，须预注册披露。

## 4. 测试独立复跑

- 定向 tests/test_round71.py：基线 worktree 复跑
  42 failed / 11 passed（缺陷复现，与开发声称一致）；
  修复版含于回归组通过。
- 相关回归（round71+70+69+market_data_l1+62_formal+63+
  64+64_integration+65+68_formal_supplement+69_formal）：
  454 passed in 41.20s exit=0（与开发声称 454 一致；
  审计与全量并发故耗时高于开发 27.98s）。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程审计独立复跑：2345 passed in 1189.44s
  (0:19:49)，real 19m51.110s，EXIT=0（日志
  experiments/round71/audit_full_test.log；与开发声称
  2345 一致，2292 基线+新增 53 吻合）。
- 既有测试文件零变更、既有断言零修改：git diff
  基线..ENG -- tests validation 仅新增 test_round71.py。

## 5. manifest / 密钥 / 隔离 / 脏文件

- manifest55 独立复算 frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}；本轮改动
  文件与冻结清单（55 文件）交集为空。
- 密钥扫描本轮 diff 新增行：仅报告散文中出现
  token/password 等词，无真实凭证命中。隔离扫描：
  代码 diff 无券商/下单/systemd/supervisor/formal
  executor/V2 接入。
- 脏文件 5 个 sha256 与预注册记录逐一一致，未被提交/
  修改：ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
  BOOTSTRAP_EVIDENCE f1e42cb0…、label_replacement
  e0a81d13…、perf_attempt2.log dfedb073…（审计结束
  复核）。

## 6. 未验证 / 残余（NOT VERIFIED）

预注册/报告墙钟 NOT VERIFIED（提交图序可证）；真实
滑点 n=0、P8 0/100 BLOCKED_HUMAN、holdout 3/13 只
计数未读；L1/L4/L5/L6/L8/L11 PARTIAL；MAX_TICKS 为
sanity bound 非物理实测；forming 篡改后不自愈、任意
改名 exe 不可检出、exact-arg fail-closed 误拒、
structured 记录进程内伪造、volume 极端量值 float
精度损失，均沿用开发披露，审计未发现其被夸大。
新 P3x2 组（AUD71-P3-1/2）下轮处置。**NOT DEPLOYABLE**；
本结论 PASS conditional 不等于可部署/可实盘，Raw 待
协调者上传核实。
