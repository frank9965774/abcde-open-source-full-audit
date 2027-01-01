# Round73 独立审计报告（2027-01-02 北京时间）

结论：**PASS conditional**。无 P0/P1/P2；Round72 审计 hunt
新 P3x2 组（AUD72-P3-1/2）逐项真修复验证；审计 hunt 新
P3x1 组（AUD73-P3-1，见 §3）下轮处置、不阻断本轮。
基线 bc920d8，预注册 a806f64，ENG a7e44e0，开发报告
fb940a8。只在本项目内审计，严格隔离：未接入/修改/依赖
NVDA V2、四版本、formal executor、supervisor、systemd、
正式 DB；不连券商、不下单、不真钱、不付费。holdout 3/13
count-only（未读内容、未看表现、未调参、未 fetch）；
P8 0/100 BLOCKED_HUMAN；真实滑点 n=0 INSUFFICIENT_DATA
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。不上传 GitHub（协调者负责 Raw 核实）。

## 1. diff 独立审查（基线..ENG）

- 提交图序 bc920d8→a806f64（预注册单独提交）→a7e44e0
  （ENG）→fb940a8（报告），预注册在先成立；墙钟
  NOT VERIFIED。预注册时定向 64 项 21F/43P、后补
  validate 字段 2 项合计 66 项 23F/43P，开发报告如实
  披露，审计基线复跑吻合（§4）。
- 改动仅 5 文件：market_data/bars.py、
  experiments/round61/chunked_tests.py、新增
  tests/test_round73.py、预注册、full_test.log。无占位/
  假实现/未来函数/测试特判：真实类型校验、数值钉死、
  argv 精确 str 快照均为真实判定逻辑，无
  TODO/FIXME/mock/NotImplemented 命中。既有测试文件
  零变更、既有断言零修改（git diff 基线..ENG --
  tests validation 仅新增 test_round73.py）。
- 改动文件与冻结 manifest55 清单交集为空（清单内
  market_data 仅 __init__.py 与 normalization.py，未改）。
- AUD72-P3-1：aggregate/detect_gaps 元素、quality_report
  builder_stats、on_tick Tick 校验改
  issubclass(type(x), cls)，真子类接受、__class__/duck
  伪装拒绝、拒绝消息静态化不 repr；on_tick 保留
  invalid 计数契约（返回 []、不合并、状态不变、真实
  tick 可重试）；_bar_list 容器真实类型+静态消息；
  OHLCV.validate 全静态消息、ticks/completed 真实类型；
  数值参数（minutes/step_ms/now_ms/stale_after_ms/
  flush now_ms）真实类型校验后 int.__int__/
  float.__float__ 钉死，_is_num/_finite_num/_valid_ts_ms
  同步。语义变更（伪装 AttributeError→具名
  ValueError/invalid 计数、消息去 repr、数值子类按
  真实值判定）预注册已披露，审计探针复现一致。
- AUD72-P3-2：_run_once 入口每元素 os.fsdecode 归一
  一次为精确 str 快照（str 子类经 str.__getitem__ 切片
  取副本，不运行 __eq__/__str__/__repr__ 覆写），
  检出与 subprocess 执行共用同一快照；plugin 去重
  只认精确 str；不可归一元素保留原对象不误检、
  subprocess 既有异常传播保留、空 cmd IndexError
  保留（审计实测）。执行 argv 改归一 str 列表的
  语义变更预注册已披露。

## 2. 审计自写探针（/tmp，不进仓库）

92 项，基线 worktree（bc920d8）46/92 通过 → 修复版
81/92 通过；修复版 11 项失败全归 §3 新 P3 组，预注册
范围内零失败。覆盖：aggregate/detect_gaps/quality
三入口 __class__ 伪装/duck 敌意 repr/混入伪装/真子类
接受（伪装 property 与敌意 repr 运行 0 次、具名
ValueError）、容器 str/bytes/dict/int/None/duck 拒绝
与 tuple/generator 物化、builder_stats dict 子类接受
与伪装/duck 拒绝、数值参数 EvilInt/EvilFloat 钉死
（合法接受/非法拒绝、敌意比较运行 0 次）、validate
字段 duck/ticks/completed 伪装拒绝、on_tick 伪装/
duck/None/dict invalid 计数+状态不变+重试+Tick 子类
接受；chunked fake exe（临时目录新建脚本，绝不
symlink 真实文件）argv0/bytes/Path 形式不伪造、
EvilStr exact-arg 与 echo fail-closed 检出、PathLike
__fspath__ TOCTOU argv0/exact-arg 钉死首次值且每元素
调用 1 次、PathLike 返回 EvilStr/bytes 检出、正常
echo/tuple/EvilStr 无害参数按内容执行、不可归一
int/None/bool/float/list/bytearray/敌意 __fspath__/
返回非 str-bytes 异常传播不误检、空 cmd IndexError、
plugin 去重 EvilStr 真实 pytest structured_ok
counts={passed:1}。另补充实测（不计入 92 项）：
load_history_csv 坏 CSV + EvilStr path 错误格式化
运行敌意 __format__ 1 次抛 RuntimeError；
ReconnectPolicy EvilFloat(-1.0) base_s 被接受且
next_delay 返回 -1.0、EvilInt(-1) max_attempts 被接受。

## 3. 新发现分级

- P0/P1/P2：无。
- AUD73-P3-1（新）：bars 未命名入口同根残余仍
  isinstance+repr/未钉死比较（开发已披露
  ReconnectPolicy/load_history_csv 等未命名入口，
  审计核实并扩至同类）：(a) ReconnectPolicy
  base_s/cap_s/max_attempts/reason/ts_ms 拒绝消息
  repr 被拒对象、max_attempts/reason isinstance 可被
  __class__ 伪装骗过并运行伪装 property，数值比较
  用原对象——EvilFloat(-1.0) base_s、EvilInt(-1)
  max_attempts 被接受（负 delay 实测）；(b) Tick.validate
  price/volume 比较用原对象，EvilFloat(-5.0) price/
  volume 绕过 >0/>=0 判定被 on_tick 合并（invalid
  未计数）；OHLCV.validate OHLC 一致性比较同理，
  EvilFloat high 绕过不一致拒绝；(c) quality_report
  builder_stats 经 `or {}` 运行 dict 子类敌意
  __bool__；(d) load_history_csv 错误消息格式化
  path，EvilStr path 敌意 __format__ 运行。均为
  进程内敌意子类/伪装、内部调用方传普通类型不可达，
  且真子类敌意代码可运行属既有披露残余，故 P3。
  下轮将这些入口同步为真实类型校验+静态消息+数值
  钉死（Tick/OHLCV.validate 比较改钉死值）；
  market_data/interfaces.py、normalization.py 仍
  isinstance 校验同类残余，其中 normalization.py 在
  冻结 manifest55 内，处置前须协调者决定，不得自行
  重冻结。

## 4. 测试独立复跑

- 定向 tests/test_round73.py：基线 worktree 复跑
  23 failed / 43 passed（与开发声称一致）；修复版
  66 passed in 0.39s。
- 相关回归（round73+72+71+70+69+market_data_l1+
  62_formal+63+64+64_integration+65+
  68_formal_supplement+69_formal）：577 passed in
  43.20s exit=0（与开发声称 577 一致；与全量并发）。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程审计独立复跑：2468 passed in 1225.08s
  (0:20:25)，EXIT=0（与开发声称 2468 一致，2402
  基线+新增 66 吻合；与探针/回归并发故耗时高于开发
  1111.43s）。未分片冒充。

## 5. manifest / 密钥 / 隔离 / 脏文件

- manifest55 独立复算 frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}；改动文件
  与冻结清单（55 文件）交集为空。
- 密钥扫描 diff 新增行：仅报告 prose 提及
  token/password/secret 等词，无真实密钥命中。隔离
  扫描：代码 diff 无券商/下单/systemd/supervisor/
  formal executor/V2 接入。
- 脏文件 4 个 sha256 与预注册记录逐一一致，未被提交/
  修改：ALL.txt aa4d9b8d…、ROUND41_REAUDIT
  922257c4…、BOOTSTRAP_EVIDENCE f1e42cb0…、
  label_replacement e0a81d13…（git status 原样）。

## 6. 未验证 / 残余（NOT VERIFIED）

预注册/报告墙钟 NOT VERIFIED（提交图序可证）；真实
滑点 n=0、P8 0/100 BLOCKED_HUMAN、holdout 3/13 只
计数未读；L1/L4/L5/L6/L8/L11 PARTIAL；OHLCV/Tick
真子类敌意代码可运行、forming 篡改后不自愈、pytest
任意改名 exe 不可检出、带字母版本后缀/basename 不可
解码字节不检出、exact-arg fail-closed 误拒、cmd 单串
形式不在范围、structured 记录进程内伪造、真实
Windows 环境 NOT VERIFIED，均沿用开发披露，审计未
发现其被夸大。新 P3x1 组（AUD73-P3-1）下轮处置。
**NOT DEPLOYABLE**；本结论 PASS conditional 不等于
可部署/可实盘，Raw 待协调者上传核实。
