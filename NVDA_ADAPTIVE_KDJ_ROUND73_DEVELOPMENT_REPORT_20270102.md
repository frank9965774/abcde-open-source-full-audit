# Round73 开发报告（2027-01-02 北京时间，待独立审计，不自称 PASS）

基线 bc920d8（Round72 Raw 回填，审计 6e32465 PASS
conditional），预注册 a806f64（代码改动前单独提交），
ENG a7e44e0。处置 Round72 审计 hunt 新 P3x2 组
（AUD72-P3-1/2，审计报告 §3 原文为准）。只在本项目内
开发，严格隔离：未接入/修改/依赖 NVDA V2、四版本、
formal executor、supervisor、systemd、正式 DB；不连
券商、不下单、不真钱、不付费。holdout 3/13 count-only
（协调者实跑 fetch_holdout today_et=20270101
written=[]；本轮未读内容、未看表现、未调参）；P8
0/100 BLOCKED_HUMAN；真实滑点 n=0 INSUFFICIENT_DATA
NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。不上传 GitHub（协调者负责 Raw）。

## AUD72-P3-1 bars 其余入口真实类型校验

aggregate/detect_gaps 元素、quality_report（经
detect_gaps）与 builder_stats、on_tick Tick 校验由
isinstance 改 issubclass(type(x), cls) 真实类型校验
（Round72 _cur 同标准）：真子类接受（OHLCV/Tick/dict
子类行为不变）；__class__ 伪装与 duck 伪装拒绝且
伪装 property 不运行；拒绝消息静态化不 repr 被拒
对象，敌意 __repr__ 不运行；aggregate/detect_gaps/
quality_report 具名 ValueError，on_tick 保留既有
invalid 计数契约（stats["invalid"]+=1 返回 []，不
合并、状态不变、真实 tick 可重试），此前伪装抛
AttributeError 且 invalid 未计数。

同根一并修（预注册披露）：_bar_list 容器判定改
真实类型+静态消息（list/tuple/generator 物化语义
不变）；OHLCV.validate 全部静态消息、ticks/completed
真实类型校验（validate 经 aggregate 等入口可达，
字段敌意 repr/spoof 不再运行——此 2 项定向测试在
预注册后补入，见下）；数值参数钉死：aggregate
minutes、detect_gaps step_ms、quality_report/
flush_completed now_ms、stale_after_ms 先真实类型
校验（子类接受、bool 拒绝口径不变）再
int.__int__/float.__float__ 归一精确值判定与运算，
子类 __eq__/__le__ 敌意覆写不运行；
_valid_ts_ms/_is_num/_finite_num 同步真实类型+归一
判定，合法值判定不变。

语义变更披露：__class__ 伪装此前 isinstance 通过
后抛 AttributeError/运行敌意代码，现具名
ValueError（on_tick 计 invalid）；错误消息不再含
被拒对象 repr（grep 核对既有断言无一依赖）；
数值子类按真实数值判定。既有断言零变更。

## AUD72-P3-2 chunked argv 身份钉死

_run_once 入口每元素归一一次为精确 str 快照，
检出与 subprocess 执行共用同一快照，永不分叉：
os.fsdecode 成功者（str/bytes/PathLike）转精确
str（str 子类经 str.__getitem__(x, slice(None))
取副本，不运行 __str__/__eq__/__repr__ 覆写；
bytes surrogateescape 往返字节不变），__fspath__
每元素至多调用一次；plugin 去重只认精确 str。
EvilStr("pytest")/-mpytest exact-arg 现检出注入
structured plugin，fake exe stdout 伪造 counts=
{passed:999} 被 structured_invalid 挡下；PathLike
TOCTOU（检出 /bin/echo、执行 fake pytest 等）钉死
首次归一值执行。不可归一元素（int/None/bool/
float/list/bytearray/__fspath__ 抛错或返回非
str-bytes）保留原对象：不误检、subprocess 既有
异常传播保留（TypeError/RuntimeError，敌意
__fspath__ 可能在 subprocess 内再调用抛错，无
执行无伪造）；空 cmd 既有 IndexError 保留；
正常 str/bytes/Path/tuple 形式行为不变。

语义变更披露：执行 argv 改为归一后普通 str 列表
（bytes/Path/PathLike/EvilStr 以归一字符串内容
执行，POSIX 字节等价）；EvilStr exact-arg 与
PathLike TOCTOU 此前可绕检出，现关闭。

## 测试证据

- 定向 tests/test_round73.py 66 项：基线 bc920d8
  worktree 实跑 **23 failed / 43 passed**（预注册
  时 64 项 21F/43P；预注册后补 validate 字段敌意
  2 项，基线同为失败，合计 23F/43P 如实记录）；
  修复后 **66 passed**。
- 相关回归（round73+72+71+70+69+market_data_l1+
  62_formal+63+64+64_integration+65+
  68_formal_supplement+69_formal，Round72 审计
  口径 511+新增 66）：**577 passed** in 29.94s。
- 全量 .venv/bin/python -m pytest tests validation
  -q 单进程：**2468 passed in 1111.43s exit=0**
  （2402 基线+66 新增吻合；日志
  experiments/round73/full_test.log）。未分片冒充。
- manifest55 独立复算 frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED，_drift()={}；改动文件与冻结清单
  交集为空。密钥扫描 diff 新增行无 token/
  password/secret/api-key/private-key/credential/
  bearer 命中；隔离扫描无券商/下单/systemd/
  supervisor/formal executor 接入。
- 脏文件 4 个 sha256 与预注册记录一致，未提交/
  未修改：ALL.txt aa4d9b8d…、ROUND41_REAUDIT
  922257c4…、BOOTSTRAP_EVIDENCE f1e42cb0…、
  label_replacement e0a81d13…。

## 残余 / NOT VERIFIED

OHLCV/Tick 真子类敌意代码可运行（接受子类既有
残余，含字段子类敌意运算）；forming 篡改后不
自愈；ReconnectPolicy/load_history_csv 等未命名
入口仍 isinstance+repr（本轮范围外）；pytest 任意
改名 exe 不可检出、带字母版本后缀/basename 不可
解码字节不检出、exact-arg fail-closed 误拒保留、
cmd 单串形式不在范围、structured 记录进程内伪造
残余、真实 Windows 环境 NOT VERIFIED；预注册/
报告墙钟 NOT VERIFIED（提交图序可证）；真实滑点
n=0、P8 0/100 BLOCKED_HUMAN、holdout 3/13 只计数
未读。**NOT DEPLOYABLE**，待独立审计，Raw 待
协调者上传核实。
