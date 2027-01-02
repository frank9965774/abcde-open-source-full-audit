# Round84 Normalization 解冻决策（只读分析，2027-01-02）

结论：**本轮不解冻**。market_data/normalization.py
（202 行）及 manifest55 冻结文件本轮零修改、不更新
manifest、不重生成 SHA。OPEN 项继续 OPEN，待人工
审批点（见末节）决策后另轮处置。开发侧不自评 PASS。

## 现状与冻结面

- normalization.py 在 validation/FROZEN_SHA256.json
  manifest55 内，文件 SHA256
  c33475de17b05a50d5ca1b58f13473324bcd1109e7b4273e2482b99c0fc7d55e
  与 manifest 登记一致（本轮只读复算）。bars.py /
  interfaces.py 不在 manifest55 内（本轮可改，见
  AUD83-P3-1 修复）；normalization.py 是三者中唯一
  冻结者。
- 职责：L2 标准化。Bar/NormalizedBar（frozen
  dataclass）、to_normalized（dict/L1 OHLCV/对象 ->
  NormalizedBar，end-label 时间戳语义）、normalize
  （去重/冲突拒绝/严格递增）、gaps/gap_report、
  filter_session、check_stream。无券商/下单/网络。
- 调用链（仓内只读 grep）：生产侧 indicators/
  technical.py、regime/regime.py、backtesting/
  engine.py 引用 NormalizedBar/to_normalized；
  validation/multiday.py、p4_p10.py 用 normalize/
  gap_report；测试 test_l2_normalization、
  test_layers2_12、test_l3/l4/l12、test_p1_audit 等。
  即 L2 输出是 L3 指标/L4 regime/回测的输入契约，
  时间戳 end-label 语义（2026-12-29 修正）被多层依赖。

## OPEN 风险（与 bars/interfaces 同类，未处置）

normalization.py 未做 Round74-84 的敌意对象硬化，
同类残余具名（只读代码审查，未实测敌意探针，
标 NOT VERIFIED 的不写已证实）：

1. isinstance 校验（_validate/_raw_*）：__class__
   property 伪造可绕过/触发敌意代码（bars/interfaces
   已改 issubclass(type(x),...) 真实类型检查）。
2. getattr(obj, ...) 读取输入对象字段
   （to_normalized 对象分支）：敌意 property/
   __getattribute__ 可运行并抛非 NormalizationError
   异常；dict 分支 obj.get/obj[k] 对 dict 子类敌意
   override 同理。
3. float(v)/int(v)/str(...) 转换（_raw_num/_raw_ts/
   symbol/source）：数值/str 子类敌意
   __float__/__int__/__str__ 可运行、返回值可伪造。
4. 错误消息 f-string {v!r}：敌意 __repr__ 可运行/
   抛错，掩盖原 NormalizationError。
5. Bar/NormalizedBar 无 Round83 式 __getattribute__
   字段快照：子类同名字段 property 对 astuple/asdict/
   外部字段访问仍可运行敌意代码；validate() 用
   self.ts_ms 等普通属性访问，同理。
6. normalize/gaps 对输入序列直接迭代/sorted key
   lambda x.ts_ms：敌意序列/元素属性可运行。
   （以上均为代码审查推断，本轮未跑敌意探针实测，
   逐项 NOT VERIFIED；正常路径由既有测试覆盖。）

风险等级判断：输入在当前系统内来自 L1 bars/CSV/
validation 数据，非外部不可信对象直达；敌意子类
场景属防御纵深一致性问题，与 Round74-84 各 P3
同级。未发现正常数据路径的正确性缺陷（时间戳/
去重/缺口语义有既有测试钉住）。故不构成必须立即
解冻的 P0/P1；但与已硬化模块口径不一致，长期
OPEN 需具名跟踪，不能假装已关闭。

## 解冻影响（若未来批准）

- 改 normalization.py 任一字节即破 manifest55
  （f77b7b1c）：须同步重生成 FROZEN_SHA256.json
  对应条目 + manifest 总 SHA，所有钉住
  EXPECTED_MANIFEST_SHA256 的测试（test_round55-70
  等多处）与历史报告引用随之失效/需更新——历史
  FAIL/历史结论不改写，但新 manifest 须新登记，
  审计须复核 drift 仅 normalization 一项。
- 行为面：硬化若改变异常类型/消息/接受域（如
  str 子类 symbol 此前接受、硬化后 exact 化），
  L3/L4/回测/validation 调用方与既有测试可能
  连锁失败；时间戳语义、去重/冲突、session 分类
  必须逐值不变（characterization 先行）。
- 研究面：manifest55 是 holdout/冻结证据链一环；
  解冻重冻结须证明未读 holdout、未改其余 54 文件、
  研究状态不变。NOT_DEPLOYABLE 不变。

## 替代方案（不解冻时）

1. 调用方侧硬化（已部分存在）：L1 bars 输出已
   pinned exact 值，to_normalized 收到的是正常
   OHLCV 时风险面小；可在非冻结调用方加真实类型
   预检，但无法覆盖 normalization 内部 getattr/
   float 转换，属缓解非关闭。
2. 新模块并行：新建非冻结 hardened 标准化模块、
   调用方逐步迁移、旧模块只留冻结证据——双实现
   漂移风险、迁移面大（L3/L4/回测/validation），
   不推荐无审批推进。
3. 维持 OPEN + 本决策文档具名：本轮采用。风险
   已知、等级 P3 级、正常路径无缺陷证据。

## 验证成本（未来解冻轮预估）

预注册+characterization（正常路径逐值）+敌意探针
定向（isinstance 伪造/getattr property/float 子类/
repr 敌意/astuple property，基线红）+硬化实现+
L2/L3/L4/L12/validation 回归+完整全量（约 5 分钟
量级）+manifest 重生成与 drift 单项复核+独立审计。
约一个完整轮次；不可与其它大改同轮混做，以免
manifest 变更归因不清。

## 回滚

解冻轮以独立分支/worktree 推进：回滚 = 弃分支，
主线 manifest55 与 normalization.py 原样保留；
若已合并后发现回归，revert 该轮提交并恢复旧
manifest（旧 SHA 仍在历史提交中可复算）。本轮
零修改，无回滚需求。

## 人工审批点（解冻前必须逐项批准）

1. 是否批准解冻 manifest55 中 normalization.py
   一项并重生成 manifest（新总 SHA 登记）。
2. 硬化口径：与 bars/interfaces 同标准（真实类型/
   pinned 转换/静态错误消息/__getattribute__ 字段
   快照）还是仅修高风险子项；接受域收紧逐项披露。
3. 是否同轮更新钉住 EXPECTED_MANIFEST_SHA256 的
   历史测试断言（改断言须逐处说明，非删掩盖）。
4. 独立审计范围：drift 单项证明 + 其余 54 文件
   逐字节未变 + holdout 未读证明。

以上未批准前，normalization 继续 OPEN 冻结，
任何轮次不得顺手修改。
