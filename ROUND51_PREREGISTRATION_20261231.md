# Round51 预注册（OOS P2 修复 + P3 逐项 + RALLY_FADE 稳健性 + H1–H4 冻结）

日期：2026-12-31。本文件在任何 Round51 代码运行、任何
Round51 计算之前单独提交；Round51 代码运行前校验本文件
SHA256，不一致拒绝运行。基线 HEAD dd50d6d（Round50 独立
审计 PASS 有条件：开发 c604418 + OOS 评估器 826b8ca，
1131 passed，manifest55 f77b7b1c drift={}，新增 P2×1、
P3×5；holdout 2/13 只计数未读未评估，P8 人工标签 0/100，
真实滑点 n=0，NOT DEPLOYABLE）。四脏文件
（NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、
NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、
docs/label_replacement_record.md）原状不碰不提交。

隔离：十二层独立研究，禁 V2/V3.6/券商/订单/网络/付费，
不复用其他采集 Engine DB。只用本地 20 天 1m
（20261130–20261228，训练 13 天至 20261216 / 验证 7 天
20261217–20261228，严格时间切分，双切分都报）。
holdout（>20261228）只计数 2/13，不读不看不评估；
P2 修复完成并经独立复审之前，禁止真实 13/13 评估，
本轮绝不执行真实评估。验证集已被 Round48/49/50 复用，
本轮一切旧数据结果均为探索性（hypothesis-generating），
不得宣称 OOS 通过，不得用旧验证集调参：本文件所有阈值
或来自 Round49/50 已冻结字面量，或为自然边界（0），
或为本文件预先写死的稳健性门槛，运行后不得更改。

交易口径沿用冻结实现不改：KDJ(9,3,3) 已收盘金叉，
预热 35 根，次根开盘入场，单仓位，止盈 +0.30%、
止损 -0.25%（同根双触先止损），死叉收盘出场，
最长持有 60 根，日末平仓，名义 20000 美元/笔，
主成本费用 4.20 美元往返 + 滑点 2bp/边。量能清零
不可用，不使用量能特征。未来数据只作评估，绝非特征；
实时特征只用金叉根及之前已收盘 bar。跳空穿透止损按
止损价成交、入场根整根高低参与 TP/SL 判定，为冻结
口径的乐观假设，明示不改变。不删亏损，完整矩阵报告。

## 1. 最高优先：OOS 一次性门 P2 修复规格（Round50 审计）

对象：corecap/round50_oos.py。假设/阈值/判定规则不变
（experiments/round50_oos/PREREGISTRATION.md 640f79a
冻结、SHA 75823c90 不改）：H1 唯一主假设 sep<=5.5799
信号级排除，H2/H3 描述性，n>=100 各组否则
INSUFFICIENT，SUPPORTED 需 H1 未舍入期望>0 且优于
A 基线未舍入期望且 PF 未舍入>1（PF null 且期望>0
视为满足）。修复只动门禁/校验/一次性机制：

- 真实评估 result_path 必须恰为默认路径
  experiments/round50_oos/results.json（解析后绝对路径
  相等）；result_path=None 或任意其他路径在真实模式
  一律结构化 REFUSED，不计算、不写文件、不占 claim。
- 合成模式须显式 synthetic=True 且 symbol="SYNTHETIC"
  且全部日期为 2099 年合成保留区间的合法工作日且
  result_path 非默认路径、非 None；结果与 claim 均
  标注 SYNTHETIC。合成模式拒绝真实日期/真实时间戳
  数据，不得污染真实 claim/result；真实模式拒绝
  synthetic 标记、合成日期与非 NVDA 标的。
- evaluate_days 不再公开可用：公开名调用一律抛
  PermissionError 拒绝计算；内部计算函数须持模块私有
  门禁 token（仅 evaluate 在 claim 成功后传入），
  无 token/错 token 拒绝。group_signals 纯过滤保留。
- 计算前原子 claim：全部校验通过后、任何信号/表现
  计算之前，以 O_EXCL 创建 claim 文件（真实模式固定
  experiments/round50_oos/CLAIM.json；合成模式为
  result_path 同目录的 <result 名>.claim.json），写入
  eval_days、输入内容哈希、预注册 SHA、模式标记并
  fsync 文件与目录。claim 已存在（无论 result 是否
  存在，含崩溃/写失败残留）一律 REFUSED，绝不重跑
  窥看；result 已存在而 claim 缺失同样 REFUSED。
  并发双启动只有一个能 claim 成功并计算，另一个
  REFUSED。claim 创建失败（如目录不存在/不可写）
  在计算前 REFUSED，计算次数为零。计算抛错或结果
  写失败后 claim 保留，重复启动 REFUSED。
- 输入校验（claim 与计算之前，任一失败 REFUSED 且
  计算为零）：symbol 真实模式必须为 "NVDA"；日期须为
  8 位 YYYYMMDD 合法日历日期、工作日、>20261228
  （合成模式为 2099 保留区）、互不重复、严格递增；
  每日 K 线数 >390 拒绝整批，完整日定义 380–390 根，
  <380 根不计入 13 天（沿用预注册，不插值不补造），
  完整日 <13 拒绝；只评估按日期排序前 13 个完整日，
  只对这 13 天做 bar 内容校验（不窥看其余日子内容）。
  每根 bar：start_ms 为 int、分钟对齐、严格递增无
  重复、America/New_York 日期与声称日期一致、ET 时间
  在 09:30–15:59 内、OHLC 有限且 >0、
  high>=max(open,close,low)、low<=min(open,close,high)、
  volume 有限且 >=0；13 天内容哈希（相对分钟偏移 +
  OHLC）互不相同，整日复制拒绝。
- 判定不用舍入值：期望/PF/净额同时输出未舍入 raw
  字段与展示舍入字段，verdict 只比较 raw。逐笔
  net_usd 在冻结模拟内按美分舍入属模型口径，明示。
- claim 状态只读监测：claim_status() 返回
  NO_CLAIM / CLAIMED_NO_RESULT（崩溃嫌疑，禁止自动
  重试）/ EVALUATED，不触发任何计算或恢复动作。
- 信任模型明示：以上防 API 层误用与绕过（None/换
  路径/公开计算函数/并发/崩溃重跑）；能改源码或伪造
  时间戳重贴真实 bar 的代码所有者不在防护范围，
  报告不得声称绝对不可绕过。

绕过攻击与并发测试须覆盖：None 路径、换路径、公开
evaluate_days、无 token 内部调用、合成冒充真实、
真实冒充合成、非法日期（99999900、20261242、周末、
重复、倒序、<=20261228）、>390 根、379 根不完整、
标的错误、时间戳日期不符/盘外/重复/倒序/非分钟
对齐、OHLC 非法、整日复制、claim 已存在、result
已存在、目录不存在、并发双线程、计算抛错后重跑、
写失败后重跑、舍入翻转判定。全部拒绝路径计算为零
（以内部计算函数计数探针证明）。

## 2. P3 逐项修复规格（修代码，非只改文字）

- P3-a LOCO 浮点并列：leave-one-component-out 分数
  改为剩余分量按固定顺序直接求和并舍入 9 位小数后
  再排名（Spearman 并列取平均秩），不再用总分减
  分量。Round51 重算并与 Round50 旧值对照披露，
  旧三位小数不可复现值作废明示。
- P3-b RALLY 段首口径：段首统计同时报全部段首数、
  i>=29（30 根窗可用）段首数与 i<29 排除数；峰值
  特征统计明确标注仅 i>=29 段首。代码实现计数，
  非仅报告文字。
- P3-c sep 分档边界：D 分档对齐预注册
  [0,1)/[1,2.87)/[2.87,5.5799]/(5.5799,8]/(8,inf)，
  sep 恰等于 8.0 归 (5.5799,8] 档；标签与代码一致，
  边界单测锁定。sep 恰等于 5.5799 仍归 <= 档。
- P3-d OOS 输入校验：见 §1（日期/标的/时间戳/根数/
  内容复制/未舍入判定），代码实现。
- P3-e 传递导入隔离：corecap/evidence.py 顶层对
  execution.paper、market_data.feed、monitoring.health
  的导入改为使用函数内懒导入（L1 feed 演练、L8、
  L11），使研究/OOS 入口顶层导入闭包不再包含三者；
  Round51 实现传递导入闭包检查（AST 区分顶层与
  函数内懒导入），断言闭包无 broker/longbridge/
  socket/requests/urllib/subprocess/V2 模块，并以
  子进程实测 import 后三者与 socket 未加载。表述
  改为"不实例化/不调用，懒导入仅在离线演练函数内"。
  另披露滞回参数 reversal_confirm=5（代码常量核对）。

Round50 核心 results.json 因 P3-a/b/c 代码修正重跑
更新，旧 SHA dd34bc83 作废明示；两次运行逐字节一致。

## 3. RALLY_FADE 稳健性（旧 20 天，探索性）

宇宙（双切分 + 合并描述，信号级/交易级明示）：
RF_trade = A 基线交易中金叉根 streaming 标签为
RALLY_FADE 者（与 Round50 可比）；RF_signal = 仅
保留 RF 金叉信号后模拟；RF_low = RF 且 sep<=5.5799
且 dev_sma20_pct<=0 的金叉信号后模拟（§4 候选，
阈值冻结于本文件，旧数据只作描述不调参）。
每宇宙每切分报告：

- 逐日收益分布：逐日 n/净额/期望全表，逐日净额
  分位数、盈利日占比、最佳/最差日。
- 去最佳日、去最佳两日后期望/净额；留一日（LODO）
  期望 min/max；留一逐周（ISO 年-周分组，逐周
  剔除）期望 min/max 与逐周表。
- 时段：入场根索引分档 [35,90)/[90,150)/[150,210)/
  [210,270)/[270,330)/[330,390)（索引 0=09:30 ET，
  档界对应 10:05/11:05/12:05/13:05/14:05/15:00），
  各档 n/期望/PF/胜率。
- 特征稳定：K 分档 (-inf,30)/[30,45)/[45,inf)；
  J 分档 (-inf,30)/[30,60)/[60,inf)；
  dev_sma20 分档 (-inf,-0.2]/(-0.2,0]/(0,inf)；
  run10 分档 (-inf,-0.2]/(-0.2,0]/(0,0.2]/(0.2,inf)；
  sep 分档 [0,1)/[1,3)/[3,5.5799]/(5.5799,inf)。
  各档双切分 n/期望与符号一致性；特征均值/中位
  双切分对照。
- 标签延迟：金叉根标签年龄（段内根数）分布与年龄
  分档期望；每日首个 raw RF 与首个 streaming RF
  索引差；段首（i>=29）到段内首个 RF 金叉的延迟；
  标签延迟敏感性：信号过滤改用 stream[i-1]/
  stream[i-3]/stream[i-5]（更旧标签，因果）后期望，
  与 stream[i] 对照。不用未来标签作特征。
- 成本：滑点 0/2/3/5/10/20 bp/边（费用 4.20）
  期望网格，费用翻倍（8.40，滑点 2bp）期望，
  盈亏平衡滑点。线性恒等假设明示，真实滑点 n=0。
- 极端止盈主导：退出原因（TP/SL/死叉/最长持有/
  日末）n/净额/占比；TP 交易净额占总净额与总盈利
  比；去最佳 1/3/5 笔后期望；最佳 1/3/5 笔盈利
  占总净额比；非 TP 交易期望。

## 4. H1–H4 预注册（新数据一次性，本轮不评估）

候选策略 RF_low（冻结定义）：streaming RALLY_FADE
且 sep<=5.5799（Round49 训练 Q3 字面量）且
dev_sma20_pct<=0（自然边界）的金叉信号，信号级
过滤后按冻结交易口径模拟。假设由 Round49/50 同
数据事后观察生成（RF 双正、sep>5.5799 与 dev>0
子集双负），含选择偏差，不是证据；旧验证集禁止
再调参，阈值自本文件提交起冻结。

样本（冻结）：Round50 H1 一次性窗口（前 13 个完整
holdout 日）之后的下 13 个完整交易日（即完整
holdout 日第 14–26 个，按日期排序，不挑日子）；
完整日 380–390 根、日期 >20261228、严格递增；
RF_low 交易 n>=100，否则 INSUFFICIENT（不延长、
不换阈值、不重测）。评估须另行实现锁定评估器
（claim/确认/一次性机制同 §1 规格，独立 claim 与
result 路径 experiments/round51_oos/），本轮不
实现、不运行、不查看该窗口任何数据。主成本
4.20 + 2bp/边，判定用未舍入值。

- H1 净期望为正（主假设）：RF_low 每笔净期望 >0
  且 PF >1（PF null 且期望>0 视为满足）。
- H2 不依赖最佳日：剔除净额最佳日后期望仍 >0，
  且最佳日净额占总净额比 <50%（总净额<=0 即失败）。
  去最佳两日只报告不作门槛。
- H3 实时特征可识别：截断不变性逐根 mismatch=0；
  RF_low 金叉平均 K 至少低于非 RF 金叉 10 点；
  RF_low 金叉平均 dev_sma20 至少低于非 RF 金叉
  0.10 个百分点；RF_low 金叉标签年龄中位 <=10 根
  且年龄 <=9 根占比 >=50%。特征只用金叉根及之前。
- H4 成本模型方向稳健：滑点 5bp/边期望 >0 且
  费用翻倍（8.40 + 2bp）期望 >0，且滑点网格
  2/3/5/10/20bp 期望严格单调递减。

判定：H1 为主，H2–H4 为稳健性门，四项全报不挑
选；任一失败即如实报告并放弃 RF_low，不回头调参、
不在同一窗口重测变体。即使四项全过，也只说明
冻结假设在该窗口未被证伪，不证明盈利、不构成
部署/实盘/模拟盘启用依据（真实滑点 n=0、P8 0/100、
真实环境 NOT VERIFIED 不变，NOT DEPLOYABLE）。

## 5. L1/4/5/6/8/11 缺口推进（本轮交付）

- L1 数据质量：§1 输入校验（标的/日期/时间戳/根数/
  OHLC/整日复制）+ 旧 20 天逐日审计汇总复算。
- L4 Regime：§3 标签延迟/段首全口径/特征稳定。
- L5 金叉入场：§3 逐日分布/集中度/时段/极端止盈。
- L6 评分：P3-a LOCO 修正重算 + P3-c sep 分档对齐。
- L8 离线订单生命周期：claim 原子性/并发/崩溃/
  写失败/重复启动的幂等证据（离线文件状态机，
  非券商订单）；费用翻倍与滑点网格。
- L11 监测：claim_status 只读状态监测，崩溃残留
  CLAIMED_NO_RESULT 明确报警口径且禁止自动重试。
十二层 PASS6/PARTIAL6/FAIL0 不因本轮自称改变。

## 6. 交付与判定

新增 corecap/round51.py、experiments/round51/
results.json、tests/test_round51.py；修改
corecap/round50_oos.py、corecap/round50_core.py
（P3-a/b/c）、corecap/evidence.py（懒导入）、
tests/test_round50_oos.py、tests/test_round50_core.py
（边界口径更新）；重跑更新 experiments/round50_core/
results.json。开发报告
NVDA_ADAPTIVE_KDJ_ROUND51_DEVELOPMENT_REPORT_20261231.md；
状态/队列/日报回填 Round50 核心与审计及本轮。
一条命令复现、两次运行逐字节一致；定向测试 + 全量
回归原始输出与退出码；manifest55 复算 drift；
Git 只提交本项目文件，四脏文件不碰。Raw 待主协调
上传，本轮不自行上传。结论无论正负如实报告；
NOT DEPLOYABLE；不自称审计 PASS，待独立审计；
P2 修复未经独立复审前禁止真实 13/13 评估。
