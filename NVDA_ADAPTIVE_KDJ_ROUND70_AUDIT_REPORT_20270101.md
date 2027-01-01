# Round70 独立审计报告（2027-01-01 归属；审计完成北京时间 2027-01-02 凌晨）

结论：**PASS conditional**。无 P0/P1/P2；Round69 新 P3x7 全部处置
经独立探针基线对照验证；hunt 新发现 P3x3 组（下轮处置，不阻断
本轮）。基线 6392142，预注册 e0eb948，开发 d01b8b6，报告 8e1d1ee。
审计与开发独立，只审计未改生产代码（新增审计探针
experiments/round70/audit_probe.py 与本报告/队列条目除外）。
隔离：只在本项目内工作，未碰 NVDA V2/四版本/formal executor/
supervisor/systemd/正式 DB，不连券商、不下单、不付费；原脏文件
（ALL.txt 修改 + 3 未跟踪）未碰未提交，sha256 与预注册记录一致；
manifest55 冻结文件未改。holdout 3/13 只计数（未读内容、未看
表现、未调参）；P8 0/100 BLOCKED_HUMAN；真实滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。不上传 GitHub（协调者负责 Raw）。日报仍用
DAILY_REPORT_20270101.md（Round70 归属 20270101，避免与开发条目
分裂），条目注明审计完成时间为北京时间 2027-01-02 凌晨。

## 1. 声称与 diff 核对

git diff 6392142..8e1d1ee 共 12 文件：5 个代码文件
（market_data/bars.py、market_data/feed.py、market_data/interfaces.py、
experiments/round61/chunked_tests.py、
experiments/round61/structured_pytest_plugin.py）+ 新增
tests/test_round70.py（collect 实测 62 项，与声称一致）+ 预注册 +
full_test.log + 队列/状态/日报各追加一条 + 开发报告。既有测试文件
零变更（tests/validation 下仅新增 test_round70.py），既有断言零
变更属实。语义变更 4 项（plugin testscollected 改 deselect 前
总数；validator 合法 -k/setup/collection/exit5 如实计数；
exit0 空选中更严拒绝；builder 溢出 tick 计 invalid）均在预注册
先行披露，diff 与披露一致，未发现未披露放宽：error/空选中永不
判 passed（探针 E/F 组验证），exit0 新增 selected>0 为更严。
历史 JSON/probe 未改写。无占位/假实现/未来函数：七项均为真实
逻辑修复（校验顺序、OverflowError 捕获、_bar_list 物化校验、
volume 溢出拒绝、exe/-mpytest 检出、plugin 计数口径、validator
会计恒等式）。

manifest55 独立复算：frozen_manifest_sha256()=
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
与 EXPECTED_MANIFEST_SHA256 一致，_drift()={}；冻结清单 55 文件，
本轮 5 个改动文件与清单交集为空（清单内 market_data 仅
__init__.py/normalization.py，未改）。

密钥/隔离扫描：git diff 新增行 token/password/secret/api-key/
private-key/credential/bearer 命中仅为开发报告/状态条目中描述
扫描本身的文字行，无密钥值、无 .env 文件、无凭证写入；diff 未
引入券商/下单/付费路径，未触冻结/脏文件。

## 2. 独立探针（审计自写，非开发测试）

experiments/round70/audit_probe.py 共 149 项，同一探针跑基线
worktree（6392142，代码目录干净；worktree 内 22 个 csv 为 CRLF
行尾差异与本轮无关）与修复树：基线 67/149 通过、82 失败；修复后
139/149 通过、10 失败，10 项全为 hunt 新发现（§3）。开发声称的
7 项缺陷在基线均复现、修复后均消失，含 hunt 变体：

- P3-a：12 种畸形 ts（str/None/bool/0/-1/float/10**30/list/dict/
  bytes/NaN/inf）x reconnect/disconnect，基线改 state 假健康，
  修复后 ValueError 且 state/events/attempt 全不变；合法流程与
  NO_SOURCE 表征不变。
- P3-b：received 10**400/-(10**400)/10**30 基线 OverflowError
  崩溃，修复后 stale=True/confirmable=False；bool/NaN/inf/str/
  None/list/Decimal/Fraction 均 fail-closed 不崩；5000/5001ms
  边界不变。
- P3-c：quality/aggregate/detect_gaps 对 123/None/str/bytes/dict/
  [None]/混合/嵌套/float/bool 统一 ValueError（基线多为
  TypeError/AttributeError）；tuple/生成器/dict-values 合法容器
  保留；生成器内部 RuntimeError 如实传播不产假数据（非缺陷）；
  on_tick 非 Tick 6 变体计 invalid 不合并（基线 AttributeError），
  Tick 子类正常接受。
- P3-d：aggregate 3x1e308/3x6e307/3x int 10**308/混合 huge-int+
  float 均具名 ValueError 不产 inf bar（基线产出 inf），3x1e307
  有限极端正常；builder 同分钟溢出 tick 计 invalid、价格不合并、
  _last_ts 不推进（同 ts 零量重试可接受，表征记录）；flush inf/
  负 volume forming 拒绝保留（负值基线亦产出，修复后拒绝）。
- A-P3-1：exe 路径/-mpytest/py.test 路径三形式真实子进程 +
  atexit 伪造 "999 passed" summary，基线 counts/class 可伪造，
  修复后 structured 记录为准（counts={failed:1}、
  ordinary_failure）；`python -m py.test` 为无效形式，
  fail-closed counts={} 不伪造。
- A-P3-2：真实 -k 运行 counts={passed:1,deselected:2}
  structured_ok passed（基线 structured_invalid 误拒）；伪造记录
  deselected>collected/outcomes>selected/partial 隐藏仍拒绝。
- A-P3-3：真实 setup/teardown/collection error 子进程均如实
  counts={passed:1,errors:1} 或 {errors:1}、ordinary_failure
  永不 passed（基线 setup/collection counts 被丢弃）；-k 选空
  exit5 counts={deselected:3} nonzero_exit；validator 伪造矩阵
  26 项（exit0/1/2/3/4/5、bool/float/负 counts、错 nonce、
  exitstatus 不符、尾随数据、重复键）全部 fail-closed；
  exit1 中 error 补足 outcome 缺口的会计歧义（setup error 与
  teardown error+缺项同形）为预注册披露设计，class 恒
  ordinary_failure，不构成假 PASS；exit2 超大 error/collected
  计数在 nonce 残余下可接受（进程内恶意代码伪造记录残余不变，
  已披露），class 永不 passed。

## 3. Hunt 新发现（P3x3 组，下轮处置）

- AUD-P3-1 feed 假健康残余：NVDAFeed(source=0) 或 source=""
  初始 state="READY"（__init__ 只判 source is None），
  on_reconnect 后却变 NO_SOURCE，前后不一致且初始为假健康方向；
  on_disconnect reason 非 str（如 123）被接受存入 events 不校验。
  内部调用方传真实 source 对象时不可达，故 P3。
- AUD-P3-2 builder 完成路径 volume 守卫不一致：forming bar
  volume 被篡改为 inf/负数后，flush_completed 已拒绝（本轮
  修复），但下一分钟 tick 到达的完成路径（on_tick bucket>
  start 分支）仍直接 emit volume=inf/负数的 completed bar
  （探针实测 emit OHLCV volume=inf completed=True）；另
  aggregate 输出 ticks 为无界 int 求和（3 根 ticks=10**400
  产出 ticks=3x10**400 的 bar，validate 对 ticks 无上界）。
  需篡改内部状态或构造极端 bar，下游 L2 有守卫，故 P3。
- AUD-P3-3 pytest exe 别名形式未检出：可执行名为 PyTest.exe
  （大小写）、pytest3、pytest-3.13 的 symlink 形式不被
  _is_pytest_cmd 检出，stdout 伪造 summary 可改 counts
  （探针实测 counts={passed:999}、counts_source=
  stdout_non_pytest；exit1 时 class=nonzero_exit 不判 passed，
  内部 runner 固定 -m pytest 故内部不可达）；反向 exact-arg
  检出使非 pytest 命令带精确参数 "pytest"（如 echo pytest）
  被误注入 plugin 判 structured_invalid（fail-closed 误拒，
  既有行为）。故 P3。

## 4. 全量复跑（审计独立单进程）

.venv/bin/python -m pytest tests validation -q 单进程，
nohup 后台 + 日志 experiments/round70/audit_full_test.log，
无中断：`2292 passed in 1226.55s (0:20:26)`，real 20m30.987s，
EXIT=0。与开发声称 2292 一致（基线 collect 2230 + 新增 62）。
审计期间探针子进程与全量并发运行，耗时略高于开发 1158.92s，
不影响结果。

## 5. 未验证 / 残余（NOT VERIFIED）

预注册/报告墙钟 NOT VERIFIED（提交图序可证，时间戳作者可设，
沿用历轮口径）；真实滑点 n=0、P8 0/100、holdout 3/13 只计数
未读；L1/L4/L5/L6/L8/L11 PARTIAL；structured 记录进程内伪造
残余、exit2 counts 不证明 selected 全部执行、volume 极端量值
float 精度损失，均沿用开发报告披露，审计未发现其被夸大。
新 P3x3 组（AUD-P3-1..3）下轮处置。NOT DEPLOYABLE；本结论
PASS conditional 不等于可部署/可实盘，Raw 待协调者上传核实。
