# Round85 独立审计报告（2027-01-02 北京时间）

审计主体：开发以外独立审计 Agent。基线 a735fe9，开发分支
round85-aud84-hardening-20270102（预注册 c6ef680 → ENG
0413f30 → REPORT efac45d），审计分支 round85-audit-20270102，
独立 worktree ~/workspace/NVDA_ADAPTIVE_KDJ_R85_AUDIT（从
efac45d 新建）。审计未改开发生产代码，探针为审计自写
（experiments/round85_audit/probe_round85_audit.py），同一探针
跑修复前基线 a735fe9 与修复后 efac45d，原始日志存
experiments/round85_audit/。研究状态不变 NOT_DEPLOYABLE；
未连 V2/V3.6/Longbridge/券商/formal/supervisor/systemd/正式
DB，未读真实 Holdout/H1-H4/claim，未改 normalization/manifest。

## 结论

**PASS conditional**。无 P0/P1/P2。AUD84-P3-1、AUD84-P3-2
审计确认 **CLOSED**（开发侧 CLOSED 经独立探针复核成立）。
性能 240 本轮重跑审计复算全过。新增 P3 两项（AUD85-P3-1/2，
均为基线已有、非 Round85 回归），登记 Round86 候选，
不阻断整合。normalization 冻结 **OPEN** 不变。

## 开工核验

- HEAD/提交链：a735fe9 → c6ef680（仅
  experiments/round85/PREREGISTRATION.md）→ 0413f30（ENG：
  market_data/bars.py、market_data/interfaces.py、
  tests/test_round85.py 新增 + experiments/round85 证据）→
  efac45d（REPORT：开发报告/残余登记/normalization 只读补充 +
  status/queue/daily 各追加 2 行）。diff 范围与预注册一致，
  历史报告/FAIL 记录零改写（diff 仅上述 20 文件）。
- 并发副本 experiments/round84/concurrent_mainline_e983db3/
  未抄入生产：本轮 diff 不含该目录；生产 bars.py/interfaces.py
  与并发副本 SHA 均不同（bars 463de1dd… vs 3b3dfadf…；
  interfaces 4956f1df… vs e9a9e303…），设计同法
  （pinned descriptor）但非字节复制。
- 主仓 4 脏文件 SHA 开工核：ALL.txt aa4d9b8d…2710d2、
  ROUND41_REAUDIT 922257c4…、BOOTSTRAP f1e42cb0…、
  docs/label_replacement_record.md e0a81d13…，与预注册一致，
  未触碰（收工复核见末节）。审计 worktree 检出 CRLF 显示 M
  的 CSV 非本轮改动，未提交未触碰（只显式 add 审计文件）。
- manifest55 复算：55 文件，manifest SHA
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  drift={}（experiments/round85_audit/manifest_check.log）。
- normalization/FROZEN 零修改：git diff a735fe9..efac45d 对
  market_data/normalization.py、validation/FROZEN_SHA256.json
  为空；normalization SHA c33475de… 与 manifest 登记一致。

## 任务一 AUD84-P3-1 敌意元类 __dict__：审计确认 CLOSED

实现核查：bars.py/interfaces.py 两份 _instance_dict 均改
_TYPE_DICT_GET = type.__dict__["__dict__"].__get__ 固定描述符
直调 + type(ns) is MappingProxyType 校验 +
MappingProxyType.__getitem__ 钉住读 descriptor。全文 grep：
type.__getattribute__(cls,"__dict__") 仅剩注释提及，无普通
路径残留；其余 object.__getattribute__ 为非字段属性既有路径。

审计探针（7 模式 raise/forged_empty/forged_desc/
forged_fake_desc/none/str/int × Tick/OHLCV/Bar/Order/Fill/
SimExecution/BarBuilder1m/ReconnectPolicy 八类，构造/逐字段
逐值/astuple/asdict/eq/repr/hash/validate/confirmable/
transition/submit/add_fill/fills/on_tick/next_delay）：

- 基线 a735fe9：7 模式全 FAIL——raise 构造即 RuntimeError
  计数=1；forged_empty/forged_fake_desc 敌意代码运行计数=234
  （靠 MRO 下层兜底得真值）；forged_desc TypeError；
  none AttributeError、str TypeError、int AttributeError 泄漏。
  继承 x2、EvilDict+同名 property 叠加、缺失字段均
  RuntimeError 计数>=1。
- HEAD efac45d：7 模式全 PASS，敌意计数=0，八类字段逐值真实；
  继承敌意元类（子类再子类）计数=0；EvilDict 实例 __dict__+
  敌意元类+同名字段 property 叠加计数=0 真实值且
  submit/add_fill 正常 FILLED；缺失字段 field/astuple/asdict
  AttributeError、validate/submit ValueError fail-closed
  不伪造，getattr 默认/hasattr 语义保留，计数=0；元类
  __getattribute__ 拦截 __dict__/__mro__/__name__/__qualname__
  计数=0。
- Enum 边界核实：EnumMeta 子类 __dict__ property 在 Enum 类
  创建期即触发 RuntimeError 计数=1（探针 INFO 行，基线/HEAD
  一致），属 _instance_dict 之外构造期边界，
  NOT VERIFIED/ACCEPTED 标记恰当，不宣称关闭属实。

## 任务二 AUD84-P3-2 引用订单字段未重验：审计确认 CLOSED

保留事实：基线缺陷为已有缺陷、非 Round84 回归（审计探针
基线复现与预注册一致）。

审计探针矩阵（同一探针基线 20/73 → HEAD 69/73，余 4 FAIL
为下述新增 P3 残余，非本任务范围）：

- 被引用他单 24 种篡改（qty=-1/0/NaN/bool、mode=LIVE/None、
  status junk/FILLED 不一致、symbol 空/非 str、limit 负/inf、
  filled 负/超量、side junk/None、ts 负/float/bool/超界、
  client 非 str/异值、id 非 str/异值）+ NEW+filled==qty：
  HEAD fills()/fills(id)/add_fill(目标)/add_fill(重复 id)
  四路一致 ValueError，状态不变（目标 filled/status/fills
  数不变、无静默修复），修复后重试成功 FILLED。基线多数
  ACCEPTED（qty/mode/status/symbol/limit/filled/side/ts 等
  两路接受、目标照常成交）。
- add_fill 目标单 10 种篡改（mode=LIVE/symbol 空/limit 负/
  ts 负/qty 负/status junk/filled 负/side junk/client 异值/
  id 异值）：HEAD 全 ValueError、不增成交、修复重试成功；
  基线 mode=LIVE/symbol 空/limit 负/ts 负/qty 负 ACCEPTED。
- 簿结构 10 种（_orders/_by_client 多余 key、缺失、双簿异
  对象、orders 异对象、非 Order 条目、非 str key、双单同
  client、同一对象双 key）：HEAD fills/add_fill 两路
  ValueError 状态不变修复重试；基线多余 key/非 Order/
  非 str key/同 client/双 key ACCEPTED。
- submit prev 5 种篡改（mode=LIVE/qty 负/status junk/symbol
  空/ts 负）：HEAD 全 ValueError 不返回 prev，修复后幂等
  返回同一对象；基线 mode=LIVE/status junk/ts 负 ACCEPTED。
- cancel 目标同 5 种：HEAD 全 ValueError status 不变，修复
  后取消成功；基线 mode=LIVE/qty 负/symbol 空/ts 负可取消。
- 正常兼容：部分/完整/多笔成交、费用分摊（BUY 两笔合计
  2.10、SELL 2.10）、过滤 fills(id)、未知 fills(id)==[]、
  重复 id 幂等返回原 fill、未知订单 OrderNotFoundError、
  超量 OverfillError、终态/已取消拒绝、取消后 fills 可读，
  HEAD 全 PASS 与基线一致。
- 既有断言零变更属实：git diff tests/ 仅新增
  tests/test_round85.py，既有测试文件零删除行、零修改；
  新文件无 skip/xfail（仅 parametrize）。无放宽/删测试。
- EvilStr 簿 key（敌意 hash/eq 子类 key）：HEAD
  ValueError fail-closed、敌意计数=0、双单 filled 不变
  （dict 精确 str 查找不运行子类 __eq__，结构校验先行）。

ACCEPTED 四项逐项核实（探针 INFO 实测，分级恰当，均为
P3 级设计边界、非关闭冒充）：

(i) 未引用非目标订单字段篡改不阻断：实测 mode=LIVE 未引用
单 fills/add_fill 他单正常，但目标化 add_fill 即
ValueError。簿结构仍全量校验；该单经 submit-prev/cancel/
add_fill 目标任一入口均被全不变量重验，无绕过成交路径。
与既有 characterization 断言一致，ACCEPTED 恰当。
(ii) filled_qty 与 fills 和不强制相等：实测
PARTIALLY_FILLED 带 filled=4 入簿、fills 和=6 后 FILLED
filled=10。既有披露语义，超量判定仍以 filled+fill<=qty
把关，ACCEPTED 恰当。
(iii) 身份字段改另一有效值不可区分：实测 qty 10→20 后
add_fill 10 落 PARTIALLY_FILLED。无提交快照确不可区分，
简单冻结会破坏合法生命周期字段；无效值已全拒，
ACCEPTED 恰当。
(iv) 直接 Order.transition 只验状态：实测 mode=LIVE 单
transition(CANCELLED) 成功。SimExecution 入口
（submit/cancel/add_fill/fills）均已重验，transition 为
进程内直接调用面，ACCEPTED 恰当。

## 任务三 性能门 240：审计复算全过

复算 experiments/round85/perf240_attempt1.json 原始数据
（experiments/round85_audit/perf240_recompute.log）：6 形状
small/sine/modal/flat/unequal/truncated × 4 负载
idle/load3/load4/concurrent_full_pytest × 10 = 240 次，
逐次 seconds_raw 复算：全部 <5.0 秒，exceedance=0，
invalid_runs=0，24 组 verdict 全 PASS，overall PASS。
最差 load4 small13 max 2.992568s；idle 最差 sine13
0.559297s；load3 最差 sine13 1.999529s；concurrent 最差
sine13 1.045489s，与开发报告一致。日志
perf240_attempt1.log 240 条 run 行、HEAD c6ef680、命令、
EXIT=0 记录完整；JSON 含每条件环境前后 loadavg/内存、每
run cpu ticks/loadavg、冻结参数 90%/300 根/2bp/2 分钱/
limit 5.0、binding rule 原始未四舍五入。harness baseline
字段硬编码 f8e7a3e 已在开发报告披露，实际 HEAD 见日志首行
c6ef680（ENG 未提交态，生产代码与 0413f30 一致），披露
核实属实。仅 attempt1 一份原始记录，无失败 attempt 被隐藏
迹象（experiments/round85/ 内 perf240 仅 attempt1
json/log）。
附加记录核实：perf_additional idle/load4 JSON 与 log 一致
（add_fill 1000 单 idle max 44.25ms/load4 192.30ms；fills
1000 单 idle 31.72ms/load4 175.71ms；pinned 字段访问 10k
对 idle 13.59ms/load4 163.59ms），EXIT_IDLE/LOAD4=0。
审计抽查重跑 load4 modal/flat/small 各 3 次
（perf_spot_load4.log/json，EXIT=0）：modal max 0.997s、
flat max 1.282s、small max 3.812s，均 <5 秒、量级与开发
记录一致（环境方差内）。首次抽查因审计 --out 路径参数错误
EXIT=1，原始日志保留 perf_spot_load4_attempt_path_error.log，
非性能失败、不隐藏。

## 任务四 normalization 与残余登记

- normalization 只读补充核实：ROUND85_NORMALIZATION_
  READONLY_SUPPLEMENT.md 结论 OPEN 不变、零修改、frank
  四项审批点完整；6 项同类残余逐项 NOT VERIFIED 未写已
  证实；接口面分析（不消费 SimExecution、L1 输出不变）与
  diff 面一致。OPEN 未改 CLOSED。
- 残余逐项核对（ROUND84 → ROUND85 register）：AUD83-P3-1/
  add_fill skip/astuple property CLOSED（审计确认）保留；
  外部直接访问、丢弃 tick、nonce 等 ACCEPTED 不变；
  AUD79M/Windows/exit3/OOM/86400 NOT VERIFIED 不变；
  属性性能由 NOT RERUN 更新为本轮 240 重跑 PASS + 附加
  计时、更大簿/生产负载仍 NOT VERIFIED，历史 NOT RERUN
  记录未改写；Enum NOT VERIFIED/ACCEPTED 新增具名；
  本轮 ACCEPTED 四边界具名非关闭。无 ACCEPTED/OPEN/
  NOT VERIFIED 改写冒充 CLOSED。
- 历史 FAIL/报告未改写：diff 仅新增本轮报告/register/
  supplement 与 status/queue/daily 追加行。
- 密钥/隔离扫描（secret_isolation_scan.log）：diff 新增行
  无密钥/凭证/账户数据；perf JSON 环境快照含本机其他进程
  cmdline（supervisor/V3.6 进程名）仅为环境记录、非连接；
  生产代码新增仅 MappingProxyType import，无网络/文件/
  subprocess 调用新增。

## 新增 P3（基线已有，非 Round85 回归）

- AUD85-P3-1 submit/cancel 未全簿结构校验：_orders 多余
  key "zzz"、他单 by_client 缺失时 cancel 目标单与
  submit-prev 仍 ACCEPTED（目标自身一致性+全不变量已验，
  无错误对象被改；后续 add_fill/fills 全簿校验会拒绝）；
  预置敌意非 str key（hash 伪造+状态型 __eq__）时 cancel
  查找运行敌意 __eq__ 计数=2 后身份核对 ValueError
  fail-closed、双单状态不变。基线同行为。P3：进程内私有
  簿篡改面、NOT_DEPLOYABLE、无错误成交/取消落账。
  Round86 候选：submit/cancel 入口复用
  _validate_book_structure（注意 submit 新单入簿前簿
  校验与既有断言兼容性需预注册矩阵）。
- AUD85-P3-2 子类 __dict__ 定义为异类 getset descriptor
  （如 type.__dict__["__dict__"]）时 _instance_dict 选中后
  desc.__get__ 抛 TypeError 泄漏（构造期即失败），非统一
  AttributeError fail-closed 口径；无敌意代码运行、无伪造
  值、fail-closed 本质不变。基线同行为。P3。Round86 候选：
  descriptor 适用性校验或 TypeError 转 AttributeError。

## 测试（审计自跑，真实 EXIT CODE）

- 定向 tests/test_round85.py：基线 a735fe9（detached
  worktree 复制定向文件）48 failed/16 passed EXIT=1
  （directed_baseline.log，与预期 48F/16P 一致）→ HEAD
  64 passed EXIT=0（directed_head.log）。
- 审计探针：基线 20/73 → HEAD 69/73（余 4 FAIL =
  AUD85-P3-1 三项 + AUD85-P3-2 一项，见上）。
- 相关回归 round74-85+interfaces：1040 passed EXIT=0
  （regression.log）。
- 完整 tests+validation 单进程：3540 passed 921.31s EXIT=0
  （experiments/round85_audit/full.log，命令/EXIT 在日志；
  与开发 3540 passed 912.50s 一致）。
- manifest55 f77b7b1c drift={}（见开工核验）；主仓 4 脏
  文件 SHA 收工复核与开工逐一一致（aa4d9b8d…2710d2 /
  922257c4… / f1e42cb0… / e0a81d13…），未触碰。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、P8=0/100
BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=FROZEN_FAILED_
BASELINE、RV20=RESEARCH_FEATURE_ONLY、STRATEGY_VALIDATION=
NOT_VALIDATED、DEPLOYMENT=NOT_DEPLOYABLE。工程修复不证明
策略有效。审计分支只提交审计报告+探针/日志+status/queue/
daily 审计追加行，不提交脏文件/.venv/密钥，不改生产代码，
不整合主线、不上传 GitHub（Raw 待协调者）。
