# Round85 开发报告（2027-01-02 北京时间，开发侧）

基线主线 HEAD a735fe9，分支
round85-aud84-hardening-20270102，独立 worktree
~/workspace/NVDA_ADAPTIVE_KDJ_R85。提交链：预注册
c6ef680 -> ENG 0413f30 -> REPORT （本提交）。
开发方不自称独立 PASS、不整合主线、不上传 GitHub，
待独立审计。并发副本
experiments/round84/concurrent_mainline_e983db3/ 未读
其实现、未抄入，设计独立复现验证。

## 任务一 AUD84-P3-1 敌意元类 __dict__

基线复现（a735fe9 探针）：raise 型构造即
RuntimeError 计数=1；forged {} 计数=2 靠 MRO 下层
兜底；none 型 AttributeError、str 型 TypeError
泄漏。路径 bars.py/interfaces.py _instance_dict 的
type.__getattribute__(cls,"__dict__") 触发元类
data descriptor。
修复：两处改固定描述符评估
_TYPE_DICT_GET = type.__dict__["__dict__"].__get__
取真实 mappingproxy，type(ns) is MappingProxyType
校验，MappingProxyType.__getitem__ 钉住读
descriptor；禁普通 type.__getattribute__。
验证：6 模式（raise/forged_empty/forged_desc/none/
str/int）x Tick/OHLCV/Bar/Order/Fill 构造/字段/
astuple/asdict/eq/repr/hash/validate/confirmable/
transition + SimExecution/BarBuilder1m/
ReconnectPolicy 子类路径，敌意计数=0、逐值真实；
继承敌意元类、EvilDict+同名 property 叠加、缺失
字段 AttributeError/ValueError fail-closed、元类
__getattribute__ 拦截计数=0。语义变更披露：敌意
元类实例此前抛错/运行敌意代码，现返回真实值。
Enum 敌意元类在 Enum 类创建期触发（_instance_dict
之外），NOT VERIFIED/ACCEPTED 边界，不宣称关闭。

## 任务二 AUD84-P3-2 引用订单字段未重验

基线复现（已有缺陷，非 Round84 回归）：他单被
fill 引用时 10 种字段篡改（qty=-1/mode=LIVE/
status junk/symbol 空/limit 负/filled 负/超量/
side junk/ts 负/status-filled 不一致）fills 与
add_fill 两路一致 ACCEPTED；目标单 mode=LIVE 等
add_fill ACCEPTED 成交；_orders 多余 key ACCEPTED；
submit 返回 mode=LIVE prev；cancel 可取消 LIVE。
修复：共用 _validate_all_fills（add_fill/fills 同
口径）新增 (a) 订单簿结构全量（key exact str/
真实 Order/key 与 id/client 一致/双簿同对象）；
(b) 被引用订单+add_fill 目标全字段不变量
（symbol/side 身份/qty/limit 有限>0/id/client 与
key 一致/status 身份/mode PAPER/ts 界/filled
0..qty/status-filled 一致 FILLED<=>filled==qty），
pinned 写回只在提交点；submit prev/cancel 目标同
不变量重验（收紧披露）。拒绝 ValueError 不增
成交不改 filled/status 不静默修复，修复可重试。
正常提交/部分/完整/多笔/费用分摊/重复 id/过滤/
未知订单/超量/终态/取消定向钉住不变。既有断言
变更：零（回归全绿无改断言）。ACCEPTED 边界：
未引用非目标订单字段篡改不阻断（结构仍验）、
filled 与 fills 和不强制相等、身份字段改另一
有效值不可区分（不简单冻结）、直接 transition
只验状态。

## 任务三 性能门 240 重跑

既有 harness perf_formal_supplement.py，冻结
90%/300 根/2bp/2 分钱/每次有效 <5 秒，6 形状 x
idle/load3/load4/concurrent x 10 = 240，
attempt1 全部 PASS、exceed 0，EXIT=0。最差
load4 small13 max 2.993s；idle 最差 sine 0.559s；
load3 最差 sine 2.000s；concurrent 最差 sine
1.045s。原始日志 experiments/round85/
perf240_attempt1.log + perf240_attempt1.json
（harness 内 baseline 字段为历史硬编码 f8e7a3e，
实际 HEAD 见日志首行，披露）。无失败 attempt。
附加记录（非 240 主体）：add_fill 全簿校验
idle 10/200/1000 单 max 0.60ms/7.79ms/44.25ms，
load4 max 1.23ms/83.70ms/192.30ms；fills 200/
1000 单 idle max 7.31ms/31.72ms，load4
72.44ms/175.71ms；pinned descriptor 字段访问
10k 对 idle max 13.59ms、load4 163.59ms。
perf_additional.py/log/json 存 experiments/round85/。

## 任务四 normalization 冻结

零修改（SHA c33475de… 与 manifest 一致），
OPEN 不变，ROUND85_NORMALIZATION_READONLY_
SUPPLEMENT.md 只读补充，等 frank 四项人工审批。

## 测试

定向 tests/test_round85.py 64：基线（a735fe9
detached worktree）48F/16P EXIT=1
（experiments/round85/baseline_directed.log）->
修复后 64 passed。相关回归 round74-85+interfaces
1040 passed EXIT=0（regression.log）。完整
tests+validation 单进程 3540 passed 912.50s EXIT=0（full.log，
命令/EXIT 记录在日志）。manifest55 复算
f77b7b1c… drift={}。4 脏文件 SHA 开工收工核对
未碰。diff 密钥/隔离扫描干净（无密钥/券商/
systemd 引用新增）。

研究状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT=
3/13 COUNT_ONLY、P8=0/100、滑点 n=0、KDJ
RETIRED、RF_LOW 冻结、RV20 RESEARCH_FEATURE_
ONLY、NOT_VALIDATED、NOT_DEPLOYABLE。工程修复
不证明策略有效。
