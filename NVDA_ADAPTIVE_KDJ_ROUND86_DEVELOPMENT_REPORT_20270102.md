# Round86 开发报告（2027-01-02 北京时间，开发侧）

基线主线 HEAD 9401c98，分支 autonomous-12layer-20261229。
提交链：预注册+链核验 46f2c00 -> ENG 2495d04->
REPORT（本提交）。开发方不自称 PASS、不 merge、不上传
GitHub（协调者做），待独立审计。

## 阶段一 Round85 提交链核验

正式报告 ROUND86_ROUND85_CHAIN_VERIFICATION.md。结论：
5ccc078→a735fe9 仅并发审计补充文档（4 文件 +63/-0）；
merge 7b62e81 parents=a735fe9+fbb765c，merge tree
fd8a446b 与已审计 fbb765c tree 相同，diff 为空；
7b62e81→9401c98 仅整合报告+status/queue/daily
（4 文件 +158/-0）；9401c98 与已审计版代码/测试/配置/
manifest diff 逐项 0 行。无无审计证据代码差异，未停工。
manifest55 f77b7b1c drift={}，4 脏文件 SHA 开工记录
与 Round85 审计一致、未触碰。

## 阶段二 AUD85-P3-1 submit/cancel 全簿结构校验

基线复现（9401c98，已有缺陷非 Round85 回归）：16 种
结构损坏（_orders/_by_client 多余 key、他单映射缺失、
双簿错误映射/不同对象、同对象双 client key、非 Order
value、非 str key、敌意 str 子类/非 str key、他单
id/client 篡改、str 子类同值 key、重复 client 他对象）
× submit 新单/submit prev/cancel，基线一致 ACCEPTED
（cancel 真取消、prev 真返回、新单真入簿），敌意 key
__eq__ 在查找时运行。定向基线 55F/6P EXIT=1
（experiments/round86/baseline_directed.log，stash
复测 baseline_stash.log 同 55F/6P EXIT=1；6P 为正常
路径/ACCEPTED 边界钉住）。

修复：submit（新单/prev）与 cancel 在锁内、任何簿 dict
查找与 incoming 写回之前，先 _validate_book_structure
全簿校验（与 add_fill/fills 同一函数口径）；
_validate_book_structure 与 _validate_all_fills 的 key
收紧为 exact str（type(key) is str，items 扫描检查先于
任何 dict 操作，迭代不触发 key hash/eq；合法 key 由
submit 以 exact str 入簿，披露收紧，add_fill/fills
同步）。拒绝 ValueError：目标/prev/incoming 状态、簿、
成交逐值不变，敌意 hash/eq 计数=0，修复后重试成功
（16×3 矩阵逐项断言）。submit 新单生命周期：校验的
是现有簿，新单未入簿不算损坏，合法首次提交/
PARTIALLY_FILLED 入簿/终态拒绝/id 与 client 冲突/
幂等 prev（含成交后）不变；cancel 合法/未知 id
OrderNotFoundError/非 str id NotFound（计数 0）/终态
transition 拒绝不变。披露顺序：簿损坏+incoming 无效
先报簿损坏；未知 id+簿损坏先报 ValueError（收紧）。
ACCEPTED 边界不变：未引用非目标他单字段篡改不阻断
submit/cancel（结构全量、字段目标化，定向钉住），
目标篡改仍拒。既有断言变更：零。

## 阶段三 AUD85-P3-2 异类 getset descriptor

基线复现：子类 __dict__=type.__dict__["__dict__"] 时
Tick/OHLCV/Bar/Order/Fill/SimExecution/BarBuilder1m/
ReconnectPolicy 构造一致 TypeError 泄漏；无关类
descriptor、继承/嵌套异类同；__new__ 后字段访问
TypeError、SafetyGate 抛 TypeError（非 False）。

修复：bars.py/interfaces.py 两份 _instance_dict 选中
GetSetDescriptorType 后、调用前做适用性检查——钉住
GetSetDescriptorType.__dict__ 的 __name__/__objclass__
getter，name 须 "__dict__" 且 objclass 以 identity 在
pinned MRO 内；不适用（异类/无关/异名如 __weakref__/
__class__）AttributeError fail-closed，descriptor 从不
被调用、不静默跳过用祖先真 descriptor（与 property/
自定义 descriptor 跳过口径区别披露）；钉住 C
descriptor __get__ 的 TypeError 窄转换 AttributeError
（适用性检查后理论不可达，防御统一；不捕获其他异常、
不返空 dict）。边界：_instance_dict/构造/字段属性
AttributeError（hasattr/getattr-default 保留），
_get/_set/_state_dict 转 ValueError，SafetyGate 返回
False。正常/继承/祖先 descriptor 显式赋值（适用）
dataclass/Order/Fill/Tick/Bar/SimExecution 逐值一致，
astuple/asdict/eq/repr/submit/cancel/add_fill/fills
不变；敌意自定义 descriptor/property 计数=0 不变；
slots/缺失 AttributeError 不变。

## 性能

冻结 240 重跑（90%/300 根/2bp/2 分钱/每次 <5 秒，
6 形状 x idle/load3/load4/concurrent x10，既有
harness）：attempt1 240 次运行完成最差 3.691s，但
harness --out 路径参数错误 EXIT=1、JSON 未写，失败
attempt 保留（perf240_attempt1.log，调用错误非性能
超限）；attempt2 240/240 PASS exceed 0 EXIT=0，最差
load4 small13 2.725s，idle 最差 sine13 0.534s，
load3 最差 small13 1.991s，concurrent 最差 small13
0.931s（perf240_attempt2.log/json，原始 JSON 复算
240 exceed0；harness baseline 字段历史硬编码
f8e7a3e，实际 HEAD 见日志首行，披露）。

submit/cancel 专项（perf_submit_cancel.py/log/json，
原始逐次秒数落盘）：簿 10/200/1000/5000，idle
submit-new/prev/cancel 平均约 0.08-0.11ms /
1.07-1.10ms / 5.23-5.32ms / 26.17-26.40ms，
5000 簿 max 27.02ms；load4 噪声大，5000 簿平均
68.96-75.77ms、max 106.08ms。全簿校验使
submit/cancel 为 O(簿规模)（约 5.2us/条 idle），
经 submit 累计建簿 idle 10/200/1000/5000 =
0.001s/0.108s/2.560s/64.297s（O(n^2) 累计，如实
记录不设无条件 PASS；更大簿/生产形态 NOT VERIFIED
见残余登记）。计时簿以 raw 插入 normally-constructed
订单构建（披露），操作本身走真实入口。

## normalization 冻结

零修改（SHA c33475de… 与 manifest 一致，git diff
9401c98 对 normalization/FROZEN 为空），OPEN 不变，
只读影响分析补充见 ROUND86_RESIDUAL_REGISTER.md，
等 frank 四项人工审批，无批准不解冻
（NO AUTHORIZATION TO UNFREEZE）。

## 测试

定向 tests/test_round86.py 61：基线 55F/6P EXIT=1
（stash 复测同）-> 修复 61 passed EXIT=0
（directed.log）。相关回归 round74-86+interfaces
1101 passed EXIT=0（regression.log）。完整
tests+validation 单进程 3601 passed 914.26s EXIT=0（full.log，命令/
EXIT 记录在日志）。manifest55 复算 f77b7b1c
drift={}（manifest_check.log）。4 脏文件 SHA 开工
收工一致未碰。diff 密钥/隔离扫描干净（新增无密钥/
券商/systemd 引用；LongbridgeAdapter 既有 stub
未动）。

研究状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT=
3/13 COUNT_ONLY、P8=0/100、滑点 n=0、KDJ
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW
FROZEN_FAILED_BASELINE、RV20 RESEARCH_FEATURE_ONLY、
NOT_VALIDATED、NOT_DEPLOYABLE。工程修复不证明
策略有效。
