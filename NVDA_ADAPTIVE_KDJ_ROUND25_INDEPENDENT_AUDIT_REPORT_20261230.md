# NVDA Adaptive KDJ 第25轮独立审计报告（2026-12-30，审计方）

审计对象：开发提交 `4c942c7` + holdout 积累提交 `458aac7`
（HEAD），manifest
`916af22fe61c16c8ce8a7e1684fead5736c3f7760488c2544de5bb10864decde`，
开发全量声明 656 passed。方式：只读审计 + 自写探针
（156 项，/tmp 临时脚本，未入仓）+ 隔离 worktree 独立全量
回归。系统 **NOT DEPLOYABLE**；未连券商、未下单；holdout
未看策略表现、未看 OHLC 统计（仅日期戳/分钟标签/文件哈希）；
三脏文件（M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、
?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、
?? docs/label_replacement_record.md）未修改未提交；未上传。

## 结论：PASS（第25轮范围）/ NOT DEPLOYABLE

| 面 | 判定 |
|---|---|
| CODE_SECURITY | **PASS**（无 P0/P1/P2；新 P3 一项计数面残余，见 §3，不推进门） |
| STRATEGY_VALIDATION | **PARTIAL**（流程/证据诚实；有效性 NOT VERIFIED：holdout 1/13、滑点双池 n=0、P8 0/100） |
| REAL_ENVIRONMENT | **NOT VERIFIED**（五项未执行，不判 PASS） |
| DEPLOYMENT | **FAIL / NOT DEPLOYABLE**（按设计阻断，未达任何部署门） |

第24轮复审保留 P3（fetch 层纯形状判定）在规范日期戳下已
修复并经探针实测三面一致；开发报告 §1 闭环表述属实。

## 1. 第24轮闭环证据链（与开发报告 §1 一致）

- 原始漏洞：审计 `9e67586` PARTIAL 新 P2（提前收盘日全日
  390 形状被 integrity+evaluator 计完整日）。本审计在临时
  worktree（detached 9e67586）独立复现：
  `day_row("20271126",…390)` counted=True，普通日 210 已拒
  （early_close_shape_on_non_early_close_date），与开发报告
  §1.2 输出一致；worktree 用后已移除。
- 修复 `be39ac8`：11 文件，安全代码仅 integrity
  （full_session_shape_on_early_close_date 拒绝分支 +
  标签口径注明）、evaluator（≥390 且在 NYSE_EARLY_CLOSE
  拒绝）、+3 回归测试、manifest 重冻结 cfae0571，其余
  文档回填。与 §1.3 一致。
- 复审 `fdf618d`：报告实测探针 47/47 两层一致、隔离
  worktree 全量 649 passed（660.60s）、manifest 独立重算
  47/47=cfae0571 drift={}，结论 PASS、P2 CLOSED、P3×2
  关闭、保留 P3 一项（fetch 形状面）。与 §1.4 一致。
- 关闭判定有据：P2/P3×2 CLOSED 均有复审探针+全量证据，
  非开发自称；保留 P3 当时明确未关闭、本轮修复待复审，
  开发方未自称关闭。判定成立。

## 2. 第25轮修复探针（156 项，142 如预期，14 处不一致见 §3）

规范日期戳矩阵（fetch / integrity / evaluator 三面同驱动，
evaluator 用临时目录真实日文件带正确 time_key+非退化
OHLC）：提前收盘 20271126 的 390 拒、210/211 受；普通日
20271129/20261231/20270702 的 390 受、210/211 拒；假日
20271125/20270101/20271224 的 390 拒；周末 20271127/28
拒；无效 20271340/20270229/garbage 拒（fetch/evaluator）；
超日历 20280103、20281124 早期形状拒；20271231 全日受；
cutoff 20261228、当前日、未来日拒；缺口/重复分钟/乱序/
389/391/早期缺口（210 根 ending 13:01）拒。三面一致。

- sigpurify holdout_status（临时目录注入）：20261229 全日
  计 1、普通日早期 210 拒、缺口拒；真实目录实测
  holdout_days_accumulated=1、evaluation=NOT_READY、
  evaluated=false。
- fetch_holdout.main 磁盘重数（monkeypatch fetch/parse 为空、
  临时目录预置文件实跑 main）：全日计 1、普通日早期 210
  不计、cutoff 不计、当前 ET 日不计。重数确用
  is_complete_day，非源码字符串锁定而已。
- 日历单一数据源：NYSE_HOLIDAYS/NYSE_EARLY_CLOSE/
  CALENDAR_MAX_YEAR 全树仅 fetch_holdout 一处定义；
  evaluator/integrity import 同一对象（is 实测 True）；
  移动前后表内容逐项相同（diff 核对，含 2027-12-31 全日、
  2027-07-02 全日两条审计更正注释）；fetch 不 import
  evaluator/integrity，无循环 import；integrity 不再 import
  evaluator。旧测试断言改正属实（20261231 早期形状改拒、
  20271126 早期形状受）。
- evaluator 异常面全拒：high<low、high<close、low>open、
  NaN/inf/负/零价、常数收盘、<10 distinct 收盘、空/负/NaN
  volume、time_key +1h 时区错位、重复分钟 key、key 缺口、
  亚分钟 key、key 日期错位。integrity 标签完美计入而
  evaluator 拒的口径差仍在，已注明、方向 fail-safe。
- 滑点/未来泄漏：见 §5。

## 3. 新发现 P3：计数面非规范文件名/符号链接可虚增积累计数

探针 14 处不一致全部属同一类（无一推进 ≥13 门）：

1. 非规范 7 位日期戳：`is_complete_day("2026129",390,
   "20270105")` 返回 True（strptime 解析为 2026-12-09，
   cutoff 前日期，字典序却 >cutoff）；`"2027112"`（解析
   2027-11-02）True；`"2027011"`（解析 2027-01-01 假日）
   在 today=20270201 时 True。fetch 未做
   len==8/strftime 往返规范性校验。
2. 多段文件名：`nvda_20261229_extra_1m.csv` 被
   sigpurify holdout_status 与 main 重数计为完整日
   （split("_")[1] 取戳）；与真文件并存时同一天计 2。
3. 符号链接日文件：sigpurify 与 main 重数跟随链接计入。
4. 类型健壮性：is_complete_day 传 int/None 日期戳抛
   TypeError、rows 缺 time_et 抛 KeyError（比较/取键在
   try 外）；integrity.day_row 传无效戳抛 ValueError
   （fetch 返回 False、evaluator 跳过）。均为直调面，
   内部调用方传规范字符串/构造 dict，build_table 只生成
   规范戳，正常路径不可达；失败方向为崩溃不计数，
   fail-closed。

分级 P3 而非 P2 的依据：门权威 evaluator.complete_days
对三类全拒（实测：非规范戳 time_key 格式对齐失败、多段
文件名 parts!=3 跳过、symlink 跳过/钉 fd 路径结构化
拒绝），integrity.build_table 只查规范文件名且拒 symlink
（实测计数 0）；虚增仅落在 DATA_MANIFEST.
holdout_days_accumulated 与 sigpurify holdout_status 计数
（grep 核实后者仅入 sigpurify 结果 JSON，不被 evaluator
门消费），且需同 uid 手工往权威 holdout 目录放文件。
与第24轮保留 P3 同级同类。开发报告「除保留 P3 外未发现
其他真实问题」严格说不成立，此为计数面残余；建议下轮：
is_complete_day 加规范戳校验（8 位数字+往返一致）、
main/sigpurify 文件名须恰为 nvda_<stamp>_1m.csv 三段且
拒 symlink、重复戳去重，并补回归测试。修复前计数面
数字须以 integrity/evaluator 为准（当前真实目录无此类
文件，1/13 不受影响）。

## 4. Holdout 1/13（落盘核实，未看表现）

权威目录 ~/.local/share/adaptive-kdj/data/holdout/（不在
git 内）仅两文件，均非 symlink：
nvda_20261229_1m.csv（37782 B，SHA256
8cb3ea6f4bde77f394befcf0ccdfa7f7b07361b5b9dd19f16e6ce0f0bb97ba5d）
与 DATA_MANIFEST.json（SHA256
71c38a7cc93a952c956656be21d16d66e0c8e1bb64e1c6da6f32ed787ca0eca8）。
标签实测：390 根、09:31–16:00 精确连续序列、重复 0、
is_complete_day(today=20261230)=True。DATA_MANIFEST：
written_new_days=["20261229"]、accumulated=1、skipped 仅
20261228 cutoff、today_et=20261230、evaluation_status=
NOT_EVALUATED_ACCUMULATION_ONLY、files[0].sha256 与实测
一致、run_history 末条 2026-12-30T05:55:52Z written=
["20261229"]。cutoff 日与当前 ET 日文件均不存在。
完整性证据 JSON：generated 2026-12-30T05:55:58Z、
complete_days_counted=1、counted=["20261229"]、
status=1/13、performance_looked_at=false；逐日行
20261228 cutoff 排除、20261229 计入（SHA 同上）、
20261230 当前日未结束不计。build_table 独立重跑同为
1/13。第25轮开发只读 0/13 披露与积累提交落盘 1/13
的衔接如实，未看表现、未调参、未插值。≥13 门未达，
不评估。注：REGISTRY/matrix 仍记开发时点只读 0/13
（积累计数已记 status/queue/daily/holdout 报告），
属时点记录非矛盾，下轮回填即可。

## 5. 滑点双池与 P8

- 滑点：calibrate([]) 实测 REAL/PAPER_DEMO 均 n=0、
  INSUFFICIENT_DATA、dev 分布 {"n":0}，不报均值/分位。
  字段攻击全拒：无时区时间戳、quote>submit、
  fill<submit、signal>quote、交叉报价、NaN/inf 价、
  bool/负/零 qty、缺订单 ID、缺 quote_ts、错 symbol、
  错/bool strategy_tf_min、负/缺 volume_1m；post-cutoff
  记录直调 calibrate 被 guard 拒；posthoc 字段不入
  统计。FIXED_MODELS_BP=(2,5,10)，报告明确标注冻结
  假设演示非校准，算术表无误。校准门 n≥100 且每侧
  n≥30 未达。
- P8：pack SHA256
  789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9
  与 manifest pack_sha256 一致；pack_anchor
  f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631，
  模板 100 行 anchor 全一致、human_label 全空、其余
  标注字段全空；样本 100 条 human_label 全 null、
  sample_id 唯一、嵌套字段扫描无
  future/prediction/pnl/answer/classifier/model_label/
  regime_label（label_point_et 为时间戳非答案，features
  为窗口内描述量）；HTML 无日期、无
  future/prediction/pnl/signal/answer/classifier 字样
  （UPTREND 等为六选一选项本身）；validate ok=true，
  validate-labels BLOCKED_HUMAN labeled=0/100 exit 2
  （预期阻塞码）；frank 入口说明（打开 HTML、填 CSV
  六选一、UNKNOWN 不硬猜、不查窗口后行情、回传校验、
  ambiguous/低置信隔日复核、争议单独计数）完整无泄漏。
  BLOCKED_HUMAN 0/100 属实。

## 6. Manifest 与 diff 范围

独立重算：build_manifest() 47 文件与磁盘
FROZEN_SHA256.json 逐项相等，磁盘字节 SHA256 =
EXPECTED_MANIFEST_SHA256 = frozen_manifest_sha256() =
916af22fe61c16c8ce8a7e1684fead5736c3f7760488c2544de5bb10864decde，
逐文件归一化 SHA 47/47 一致，_drift()={}，freeze_round=
round25_fetch_date_shape_p3，protocol
63c2c25d9173dec56dfca5072fae9dd60b125ba43b2b93f819aad872d6310a22
未变。与 ROUND25_MANIFEST_SHA256_20261230.txt 一致。
diff fdf618d..458aac7 共 20 文件：安全代码仅
fetch_holdout（日历单一数据源+日期-形状校验+重数）、
holdout_evaluator（日历改 import+manifest SHA）、
holdout_integrity（日历改 import）、sigpurify_p1_fixes
（计数改 is_complete_day）、freeze_manifest/FROZEN
（freeze_round+哈希）、+7 测试与 1 处旧断言改正；其余
报告/状态回填与完整性证据。无三脏文件、无 ALL.txt
改动、密钥扫描（api_key/secret/password/token/private
key 等模式）无命中。

## 7. 全量回归（独立运行）

隔离 worktree（detached 458aac7，.venv 符号链接主树）
运行 `.venv/bin/python -m pytest tests validation -q`：
**656 passed，971.24s，exit 0**，与开发声明（656，
基线 649+7）一致。审计前后主树 HEAD 均为 458aac7，
三脏文件状态未变；worktree 已移除。

## 分级清单

- P0：无。P1：无。P2：无（第24轮 P2 已关闭，保留 P3
  规范戳面已修复）。
- P3（1，新）：计数面（fetch is_complete_day / main 重数 /
  sigpurify holdout_status）非规范 7 位戳、多段文件名、
  symlink 日文件可虚增积累计数，及直调类型健壮性
  （§3）；evaluator/integrity 门面全拒，不推进 ≥13 门，
  当前真实计数 1/13 不受影响；建议下轮规范戳+文件名
  三段+拒 symlink+去重修复并补测试后复审确认。
- 策略有效性：NOT VERIFIED（holdout 1/13 未评估、滑点
  双池 n=0 INSUFFICIENT_DATA、P8 BLOCKED_HUMAN 0/100；
  既有扣费后期望为负结论不变）。
- 真实环境：五项（真实容器部署/共享卷并发/VM 替换
  恢复/常驻 soak/断电持久性）NOT VERIFIED，未执行，
  需 frank 单独批准。
- 总体：PASS（第25轮范围），NOT DEPLOYABLE，不连券商
  不下单。
