# Round72 开发报告（2027-01-02 北京时间，待独立审计，不自称 PASS）

处置 Round71 独立审计 hunt 新 P3x2 组（AUD71-P3-1/2，见
NVDA_ADAPTIVE_KDJ_ROUND71_AUDIT_REPORT_20270102.md §3）。
基线 19372f2，预注册 bdd0225（代码改动前单独提交），
ENG f58f9dd。只在本项目内工作，严格隔离：未接入/修改/依赖
NVDA V2、四版本、formal executor、supervisor、systemd、正式
DB；不连券商、不下单、不真钱、不付费、不买 API。holdout
3/13 count-only（未读内容、未看表现、未调参、本轮未 fetch，
2027-01-01 美股假日无新增完整日）；P8 0/100 BLOCKED_HUMAN；
真实滑点 n=0 INSUFFICIENT_DATA NOT VERIFIED；
L1/L4/L5/L6/L8/L11 PARTIAL；**NOT DEPLOYABLE**。
不上传 GitHub（协调者负责 Raw 核实）。

## 修复内容（与预注册逐项一致，无口径变更）

- AUD71-P3-1（market_data/bars.py）：_validate_forming()
  在 validate() 前先做类型校验，非 OHLCV 具名 ValueError
  （静态消息 "forming bar is not OHLCV"，不 repr 对象）；
  两条完成路径（下一分钟 tick 与 flush）共用同一守卫，
  同分钟 tick 同样先过守卫，invalid/duplicate tick 先计数
  的 Round71 顺序不变。实现用 issubclass(type(cur), OHLCV)
  而非 isinstance：OHLCV 子类按 isinstance 语义接受，
  但不运行敌意对象的 __class__ property（预注册前实测
  isinstance 会运行该 property 且被伪装骗过，type() 取
  真实类型拒绝之），duck-type 伪装、validate/__getattr__/
  __bool__/__repr__ 计数敌意对象在拒绝路径代码运行次数
  为 0（定向测试断言）。completed 检查消息同步改静态
  文本，去掉 {cur!r} 插值（敌意 __repr__ 子类拒绝路径
  不运行）。fail-closed 不变：不 emit、completed/stats/
  _last_ts 全不变、_cur 原样保留；修复 _cur 后同一 tick
  可重试接受、flush 可正常完成。合法 tick 流行为不变。
- AUD71-P3-2（experiments/round61/chunked_tests.py）：
  (a) 可执行名正则扩为
  ^(?:pytest|py\.test)(?:-?\d+(?:\.\d+)*)?(?:\.exe)?$，
  检出 pytest3.13.1/pytest-3.13.1/py.test3.13.1/
  pytest-3.13.1.exe/四段版本/大小写变体；非版本后缀名
  （pytest3.13.1x、pytest-3.13.、pytest3..1、
  pytest_3.13.1、mypytest3.13.1、pytest3.13.1.exe.exe、
  pytest3.13.1rc1、myrunner）表征不检出。
  (b) argv 元素经 os.fsdecode 归一后判定：bytes argv0
  （含目录段不可解码 b'/tmp/\xff/pytest3'、Windows 风格
  反斜杠名、Path/自定义 PathLike 返回 str 或 bytes）
  检出注入 structured plugin；exact-arg 形式同步归一，
  bytes 型 [b'echo', b'pytest']、fake python 加
  b'-m' b'pytest' 同口径 fail-closed。不可归一元素
  （int/None/bytearray/敌意 __fspath__）不参与判定、
  不误检，subprocess 既有 TypeError/RuntimeError 原样
  传播（表征测试）。run_cmd 不改写。非 pytest 命令
  stdout_non_pytest 路径不变（含 bytes argv0）。

## 测试证据

- 定向 tests/test_round72.py 新增 57 项：未修复基线
  40 failed / 17 passed（2.33s，缺陷复现：_cur 非 OHLCV
  AttributeError、敌意代码被运行、duck/__class__ 伪装
  未抛错、fake exe 伪造 counts={passed:999}），修复后
  57 passed in 0.99s exit=0。含 6 种多段版本 fake exe
  stdout 伪造被 structured_invalid 挡下、真实 pytest 经
  pytest3.13.1 symlink 与 bytes argv0（pytest-3.13.1）
  运行失败测试+atexit 伪造 summary，counts={failed:1}
  structured_ok。
- 相关回归（round72+71+70+69+market_data_l1+62_formal+
  63+64+64_integration+65+68_formal_supplement+69_formal）：
  511 passed in 28.44s exit=0（Round71 回归 454 + 新增
  57 = 511 吻合）。
- 全量 .venv/bin/python -m pytest tests validation -q
  单进程：2402 passed in 1123.67s (0:18:43)，real
  18m44.478s，EXIT=0（日志 experiments/round72/
  full_test.log；2345 基线 + 新增 57 = 2402 吻合）。
  全量仅跑 1 次即通过，无修复轮次。
- 既有测试文件零变更、既有断言零修改（ENG 仅新增
  test_round72.py，git diff 基线..ENG -- tests validation
  仅该新文件）。
- manifest55 独立复算 frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}；本轮改动文件
  与冻结清单（55 文件）交集为空。
- 密钥扫描本轮代码 diff 新增行：无 token/password/secret/
  api-key/private-key/credential/bearer 命中；隔离扫描：
  无券商/下单/systemd/supervisor/formal executor/V2 接入；
  占位/未来函数自查无命中（两处均为真实判定逻辑）。
- 脏文件 5 个 sha256 与预注册记录逐一一致，未碰未提交：
  ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
  BOOTSTRAP_EVIDENCE f1e42cb0…、label_replacement
  e0a81d13…、perf_attempt2.log dfedb073…。

## 残余披露（NOT VERIFIED / 已知残余）

- forming 被整体替换/篡改后 builder fail-closed 抛
  ValueError 且不自动丢弃/修复，需调用方处置，不宣称
  自愈；合法值篡改无法自证沿用历轮披露。
- OHLCV 子类（含覆写 validate/属性的敌意子类）按子类
  语义接受，其代码在 validate/属性访问时可能运行，属
  进程内恶意子类残余（同 Round71 EvilInt 口径）；本轮
  只保证非 OHLCV 对象在拒绝路径不运行其代码。
- pytest 任意改名 exe 不可检出；版本别名只认纯数字
  多段（带字母后缀如 pytest3.13.1rc1 不检出）；basename
  本身含不可解码字节不检出（表征）；exact-arg
  fail-closed 误拒（含 bytes 形式）保留；cmd 本身为
  str/bytes 单串而非参数序列不在本轮范围（内部 runner
  固定 list）；Windows 真实路径串在 POSIX 不可执行，
  以含字面反斜杠的文件名等价验证 split+正则路径，
  真实 Windows 环境 NOT VERIFIED。structured 记录
  进程内伪造沿用历轮披露。内部 runner 固定 -m pytest，
  两形内部均不可达不变。
- 预注册/报告墙钟 NOT VERIFIED（提交图序可证）。
  真实滑点 n=0、P8 0/100、holdout 3/13 只计数未读。
  不宣称盈利/可部署。**NOT DEPLOYABLE**，待独立审计。
