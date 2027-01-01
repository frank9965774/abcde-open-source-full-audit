# Round72 独立审计报告（2027-01-02 北京时间）

结论：**PASS conditional**。无 P0/P1/P2；Round71 审计 hunt
新 P3x2 组（AUD71-P3-1/2）逐项真修复验证；审计 hunt 新
P3x2 组（AUD72-P3-1/2，见 §3）下轮处置、不阻断本轮。
基线 19372f2，预注册 bdd0225，ENG f58f9dd，开发报告
bb58355。只在本项目内审计，严格隔离：未接入/修改/依赖
NVDA V2、四版本、formal executor、supervisor、systemd、
正式 DB；不连券商、不下单、不真钱、不付费。holdout 3/13
count-only（未读内容、未看表现、未调参、未 fetch）；
P8 0/100 BLOCKED_HUMAN；真实滑点 n=0 INSUFFICIENT_DATA
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。不上传 GitHub（协调者负责 Raw 核实）。

## 1. diff 独立审查（基线..ENG）

- 改动仅 4 文件：market_data/bars.py（+13/-4 量级）、
  experiments/round61/chunked_tests.py、新增
  tests/test_round72.py、新增预注册。无占位/假实现/
  未来函数/测试特判：两处均为真实判定逻辑（真实类型
  校验、正则+fsdecode 归一），无 TODO/FIXME/mock 命中。
- 既有测试文件零变更、既有断言零修改：git diff
  基线..ENG -- tests validation 仅新增 test_round72.py。
- 改动文件与冻结 manifest55 清单交集为空（清单内
  market_data 仅 __init__.py 与 normalization.py，未改）。
- AUD71-P3-1：_validate_forming 先
  issubclass(type(cur), OHLCV) 具名 ValueError（静态
  消息不 repr），两完成路径共用守卫；completed 消息
  同步去 {cur!r} 插值。实现与预注册逐项一致，
  issubclass(type) 对 __class__ 伪装的收紧披露属实
  （审计探针复现：伪装 property 运行 0 次被拒绝）。
- AUD71-P3-2：正则扩 (?:\.\d+)*、argv 元素 os.fsdecode
  归一（exe 与 exact-arg 同口径）、不可归一元素捕获
  Exception 不误检。run_cmd 不改写，与预注册一致。
- 表征注记：_cur=None 是 builder 的空状态哨兵，与合法
  初始状态不可区分，替换为 None 按空 builder 语义处理
  （flush 返回 []、下一 tick 新建 forming），基线/修复
  同行为；预注册「None 值一律拒绝」措辞与哨兵语义不符，
  属文档措辞残余而非可修复缺陷（无从区分），下轮预注册
  措辞应避开 None。不单列 P3。

## 2. 审计自写探针（/tmp，不进仓库）

127 项，基线 worktree（19372f2）51/127 通过 → 修复版
122/127 通过；修复版 5 项失败全归 §3 新 P3x2 组，
预注册范围内零失败。覆盖：_cur 替换为 dict/object/
str/int/list/True/0/空串/bytes/tuple/set/float/OHLCV
类本身/Tick 实例 × 下一分钟 tick 与 flush 两路径
（具名 ValueError、状态 stats/_last_ts/completed 全
不变、_cur 保留、修复后重试成功）、同分钟 tick、
duck 伪装、__class__ 伪装（property 运行 0 次）、敌意
对象 validate/__getattr__/__bool__/__repr__ 计数为 0、
OHLCV 真子类三路径接受、completed=True 敌意 repr
子类拒绝不运行 repr、invalid/duplicate/out-of-order
tick 先计数顺序、flush 非法 now_ms 先具名；pytest
别名矩阵（pytest3.13.1/pytest-3.13.1/py.test3.13.1/
四段/五段/大小写/.exe/Unicode 数字 fail-closed 检出，
非版本后缀 14 形表征不检出、任意改名 myrunner 残余）、
bytes argv0（目录段不可解码检出、basename 不可解码
表征不检出、Windows 反斜杠名、surrogateescape str）、
Path/PathLike str/bytes 返回、int/None/bytearray/
memoryview/bool/list/float/敌意 __fspath__ 不误检且
subprocess 既有异常传播、fake exe stdout 伪造
counts={passed:999} 全被 structured_invalid 挡下、
bytes exact-arg（echo pytest / -m pytest / -mpytest /
混合 str-bytes / PathLike exact）fail-closed、真实
pytest 经别名 symlink/bytes argv0/PathLike argv0
structured_ok counts={failed:1} 且 atexit 伪造 summary
被 disagreement 标出、bytes 形式 -p structured plugin
重复注入仍 structured_ok（hunt 通过项）。

探针事故披露：首版探针 fake() 经 symlink 写穿
.venv/bin/pytest（写入 fake sh 脚本），审计当场发现并
以同目录 py.test 入口脚本逐字恢复（diff 一致、
pytest --version 9.2.0 验证），探针已修先 unlink
symlink 后重跑双版得上述数字；全量复跑在恢复后完成
且 2402 passed 无失败。探针预期错误 3 项如实修正
（./别名、尾斜杠、单串 cmd 均 subprocess OSError
上抛、无伪造，改按 no-forge 表征），不算缺陷。

## 3. 新发现分级

- P0/P1/P2：无。
- AUD72-P3-1（新）：bars.py 其余 OHLCV/Tick 入口仍用
  isinstance+repr 校验，__class__ 伪装可骗过并运行
  伪装 property：aggregate/detect_gaps/quality_report
  对伪装对象抛 AttributeError（'Spoof' object has no
  attribute 'validate'，property 运行 1 次）而非具名
  ValueError；aggregate 对敌意 __repr__ 的 duck 对象
  在错误消息 {b!r} 插值运行其 repr 并抛 RuntimeError；
  on_tick 对 Tick __class__ 伪装抛 AttributeError 且
  invalid 未计数。均为进程内深层伪装、内部调用方
  不可达、fail-closed 不 emit，故 P3。下轮将这些入口
  同步为 issubclass(type) 真实类型校验+静态消息。
- AUD72-P3-2（新）：chunked _run_once 对敌意 argv 元素
  身份未钉死，stdout 仍可伪造 counts={passed:999}：
  (a) PathLike __fspath__ TOCTOU——检出阶段 _norm
  多次调用 __fspath__（argv0 形审计实测共 5 次含
  subprocess），返回值序列可使检出时为 /bin/echo、
  执行时为 fake pytest 路径（exact-arg 形同理：
  检出 foo、执行 pytest）；(b) str 子类 EvilStr
  覆写 __eq__ 恒 False，exact-arg [python,-m,
  EvilStr("pytest")] 检出失效（argv0 路径形因正则
  作用于 split/lower 结果仍检出）。均为进程内恶意
  对象、内部 runner 固定 str list 形式 -m pytest
  不可达，故 P3。下轮归一结果应钉死：检出所用
  归一字符串同时作为实际执行 argv（或对 exact-arg
  用 type 精确比较），并预注册披露。

## 4. 测试独立复跑

- 定向 tests/test_round72.py：基线 worktree 复跑
  40 failed / 17 passed（缺陷复现，与开发声称一致）；
  修复版 57 passed。
- 相关回归（round72+71+70+69+market_data_l1+
  62_formal+63+64+64_integration+65+68_formal_supplement+
  69_formal）：511 passed in 40.51s exit=0（与开发声称
  511 一致；与全量并发故耗时高于开发 28.44s）。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程审计独立复跑：2402 passed in 1145.38s
  (0:19:05)，real 19m7.019s，EXIT=0（日志
  experiments/round72/audit_full_test.log；与开发声称
  2402 一致，2345 基线+新增 57 吻合）。未分片冒充。

## 5. manifest / 密钥 / 隔离 / 脏文件

- manifest55 独立复算 frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}；改动文件
  与冻结清单（55 文件）交集为空。
- 密钥扫描 diff 新增行：无 token/password/secret/
  api-key/private-key/credential/bearer 命中。隔离
  扫描：代码 diff 无券商/下单/systemd/supervisor/
  formal executor/V2 接入。
- 脏文件 5 个 sha256 与预注册记录逐一一致，未被提交/
  修改/删除：ALL.txt aa4d9b8d…、ROUND41_REAUDIT
  922257c4…、BOOTSTRAP_EVIDENCE f1e42cb0…、
  label_replacement e0a81d13…、perf_attempt2.log
  dfedb073…（审计结束复核，git status 原样）。

## 6. 未验证 / 残余（NOT VERIFIED）

预注册/报告墙钟 NOT VERIFIED（提交图序可证）；真实
滑点 n=0、P8 0/100 BLOCKED_HUMAN、holdout 3/13 只
计数未读；L1/L4/L5/L6/L8/L11 PARTIAL；forming 篡改
后不自愈、OHLCV 敌意子类代码可运行、pytest 任意
改名 exe 不可检出、带字母版本后缀/basename 不可
解码字节不检出、exact-arg fail-closed 误拒（含 bytes
形式）、cmd 单串形式不在范围、structured 记录进程
内伪造、真实 Windows 环境 NOT VERIFIED，均沿用开发
披露，审计未发现其被夸大。新 P3x2 组（AUD72-P3-1/2）
下轮处置。**NOT DEPLOYABLE**；本结论 PASS conditional
不等于可部署/可实盘，Raw 待协调者上传核实。
