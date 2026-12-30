# NVDA Adaptive KDJ 第24轮策略验证报告（2026-12-30，开发方）

状态：**待独立审计，不自称 PASS**。系统 **NOT DEPLOYABLE**。
边界遵守：不连 V2/Longbridge/券商、不下单撤单、不改四正式
V3.6、不部署不购买不删数据、不自解除安全门；真实环境五项
只完善计划、全部 NOT VERIFIED、未执行；holdout 不看表现
不调参；P8 模型不生成标签。

## 0. 基线核实（改动前）

- HEAD `7c72003592c7590df62036abf5cf9d864b45e685`
  （开发 fd32b0f、审计 7c72003，与任务给定一致）。
- `git status`：仅三脏文件（M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、
  ?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、
  ?? docs/label_replacement_record.md），本轮未修改未提交。
- manifest 重算（项目既有工具链，只读重算不写文件）：
  `build_manifest()` 47 文件与磁盘 FROZEN_SHA256.json 逐项
  相等，重算 SHA =
  `46891d5c09ff58b2b36665b03bb6640e25d5dabbbe5ff4eb0f4516766427a69e`
  = EXPECTED_MANIFEST_SHA256，`_drift()={}`。PASS（核实项）。

## A. Holdout 盲测完整性（只读计数，未看表现）

实跑既有方式 `.venv/bin/python -m validation.fetch_holdout`
（2026-12-30T04:26Z 前后，北京时间 12:26）：today_et=
20261229，written_new_days=[]，holdout_days_accumulated=0，
evaluation_status=NOT_EVALUATED_ACCUMULATION_ONLY。
即 **0/13**，未评估、未看策略表现统计、未调参。

新增 `validation/holdout_integrity.py`（只读：只数根数与
ET 分钟标签缺口/重复/顺序，OHLC/量能不进入任何统计；
完整判定与 fetch_holdout/holdout_evaluator 同源日历：
全日 390 根 09:31–16:00，提前收盘 210/211 根仅限
NYSE_EARLY_CLOSE 日期，cutoff/当前 ET 日/周末/假日不计入，
不完整日不计入 13，永不插值合成）。实跑
`--fetch-times`（fetch 只保留日戳+分钟标签）证据落
`validation/HOLDOUT_INTEGRITY_EVIDENCE_20261230.json`：

| 日期 | 星期 | 期望根数 | 磁盘实际 | fetch 实际 | 缺口/重复 | 完整判定 |
|---|---|---|---|---|---|---|
| 20261228 | Mon | 390 | 无文件 | 390（09:31–16:00 连续） | 0/0 | 不计入：cutoff 日排除 |
| 20261229 | Tue | 390 | 无文件 | 390（09:31–16:00 连续） | 0/0 | 不计入：当前 ET 日未结束（day<today_et 才计） |

- yahoo_dropped_null_bars=1（fetch 原始披露，如实记录；
  两日分钟标签仍各 390 连续，不据此推算补齐任何数据）。
- 数据不足明确结论：完整日 0，距 ≥13 门还差 13 个完整
  交易日；20261229 须待 ET 日期翻转后由积累器写入并复核
  才可能计入，本轮不预判、不推算。
- 判定：PARTIAL（积累流程与证据表就绪且实跑，数据量
  本身不足，非代码失败；策略有效性 NOT VERIFIED）。

## B. 滑点分池与字段缺口修复

- 现有样本：REAL n=0（buy 0/sell 0）、PAPER_DEMO n=0
  （buy 0/sell 0），SIMULATED_MODEL 排除 0；两池均
  INSUFFICIENT_DATA（门 n>=100 且每侧 >=30），不合并、
  不引用分布结论。轶事 138.32→138.42（+7.23bp）仍排除
  统计。只认真实可执行报价与真实成交证据，分钟 K 高低点
  （posthoc 极值）仍被丢弃、永不进入统计（测试复核）。
- 字段核查（任务要求：买卖方向/订单时间/报价时间/成交
  时间/滑点）：原 schema 有 side、submit_ts（订单时间）、
  fill_ts、由 fill vs signal/可执行报价计算的 adverse bp；
  **缺报价时间**——bid/ask_at_submit 无自身时间戳。
- 独立复现（改动前实测）：一条无任何报价时间戳的
  PAPER_DEMO 记录被 `validate_record` 接受，validated
  keys 无 quote_ts。即陈旧/事后报价与真实 submit 时报价
  不可区分，因果与新鲜度不可核。属真实缺口。
- 最小修复（两池 n=0、任何成交记录存在之前，E23 修订
  已记 REGISTRY）：`quote_ts` 必填（ISO-8601 带时区），
  因果序 signal_ts <= quote_ts <= submit_ts <= fill_ts；
  validated 记录带 quote_age_at_submit_ms，pool 统计新增
  quote_age_at_submit_ms 分布（n/mean/median/p75/p90/
  max/min）；**不设隐藏新鲜度阈值**（无依据的截止值不
  冻结，年龄分布供审计判断）；holdout_guard 同步拒绝
  post-cutoff quote_ts。既有三处测试夹具补 quote_ts。
  安全代码仅此真实问题，未动其他已通过逻辑。
- 结果文件已重跑刷新（空输入，双池 n=0，
  INSUFFICIENT_DATA；git_head_at_run 为改动前 HEAD）。
- 判定：字段/校验修复 PASS（开发方自测，待独立审计）；
  滑点校准本身 INSUFFICIENT_DATA / NOT VERIFIED。

## C. P8 人工盲标（BLOCKED_HUMAN）

- 核查实测：`p8_label_pack validate` ok（sample_count=100,
  shortfall=0）；`validate-labels` BLOCKED_HUMAN total=100
  labeled=0 unlabeled=100 invalid=[] duplicates=[]
  unknown_ids=[] anchor_mismatch=false（exit 2 预期阻塞码）。
  pack 内 human_label **全 null**、模板 human_label **全空**
  （第24轮测试断言）；样本字段无 prediction/model_label/
  future_return/pnl/signal 等答案/模型倾向字段。
- 新增可直接交给 frank 的
  `validation/P8_BLIND_LABEL_PACK_INSTRUCTIONS_20261230.md`：
  抽样方法与种子（14 日真实快照、176 候选独立 30 根窗口、
  按源文件比例分层、seed 20261229 抽 100 并打乱呈现、
  SHORTFALL 0、anchor/pack SHA）、盲标呈现（只看窗口内
  30 根、不显示日期、量能隐藏）、六标签定义、复核
  （ambiguous/confidence<0.5 隔日盲复核、改标留痕）、
  争议处理（UNKNOWN 保留、争议单独计数不删样本）、
  人工证据记录格式（模板 CSV 一行一条 + validate-labels
  输出原文）、进度口径（0/100，未满不算准确率不外推）。
  不含答案/模型倾向/未来信息；模型未生成任何标签。
- 判定：材料/流程 PARTIAL（就绪待人工）；标注本身
  BLOCKED_HUMAN 0/100，未满 100 维持阻塞。

## D. 真实环境五项计划（未执行）

docs/REAL_ENVIRONMENT_VERIFICATION_PLAN.md 第24轮补：
执行顺序与依赖（容器→共享卷→VM 替换→常驻→断电，前项
FAIL 停后续、逐项批准不变）、三时钟核对（UTC/ET/北京 +
NTP，today_et 边界入证据包，漂移超 1 秒停项披露）、
合成数据种子登记（换种子=规格变更、旧批准失效）、
证据只读保留与清理口径。五项（容器/共享卷/VM 替换/
常驻/断电）全部 **NOT VERIFIED**，本轮未执行、未申请
资源/费用。

## E. 文档回填

REGISTRY 与验收矩阵补记第23轮独立审计 PASS（7c72003，
取代「awaiting re-audit/待独立复审」）并记第24轮条目；
状态/队列/日报（DAILY_REPORT_20261230.md）记第24轮
待独立审计。

## F. 测试与重冻结

- 新增 +9 测试 validation/test_security_round24.py
  （holdout 完整性 5、quote_ts 3、P8 状态 1）。
- 定向：round24+unified_slippage 18 passed（0.48s）。
- 全量：`.venv/bin/python -m pytest tests validation -q`
  **646 passed（647.34s，exit 0；基线 637 + 新增 9）**，
  开发方实跑，独立审计仍待复跑。
- 重冻结：滑点/guard/freeze_round 改动入冻结文件，按既有
  流程 validation/freeze_manifest.py 重冻结 47 文件
  （freeze_round=round24_strategy_validation_quote_ts），
  新 manifest SHA256 =
  `46e3dea05576fb9f5ce63e6588778fe56cfe081a9dc53020c1416af5d60795a7`
  （取代 46891d5c…）；EXPECTED_MANIFEST_SHA256 同步后
  复跑 freeze SHA 不变，`_drift()={}` 核验。

## G. 分项结论（区分三类）

| 类别 | 项 | 结论 |
|---|---|---|
| 代码安全 | 基线 manifest/drift 核实 | PASS（核实项） |
| 代码安全 | quote_ts 缺口复现+最小修复+回归 | PASS（开发方，待独立审计） |
| 代码安全 | holdout 完整性工具（只读、不看表现） | PASS（开发方，待独立审计） |
| 策略有效性 | holdout 盲测 | NOT VERIFIED（0/13，数据不足） |
| 策略有效性 | 滑点校准 | INSUFFICIENT_DATA（双池 n=0） |
| 策略有效性 | P8 Regime 准确率 | BLOCKED_HUMAN（0/100） |
| 真实环境可靠性 | 容器/共享卷/VM 替换/常驻/断电 | NOT VERIFIED（未执行） |
| 总体 | 系统 | NOT DEPLOYABLE，待独立审计 |

FAIL 项：无（数据不足/人工阻塞/未实测均如实标
PARTIAL/NOT VERIFIED/BLOCKED_HUMAN，不冒充 PASS，
也不把数据不足记为代码 FAIL）。

## H. 补记：独立审计 PARTIAL 与 P2 修复（2026-12-30）

独立审计（提交 9e67586，报告
NVDA_ADAPTIVE_KDJ_ROUND24_AUDIT_REPORT_20261230.md）结论
**PARTIAL**：无 P0/P1，新 P2 一项、P3 两项。本报告上方
「待独立审计」状态已被审计结论取代；修复后状态为
**修复待独立复审，不自称 PASS**。

- P2：提前收盘日（如 20271126）出现全日 390 根形状时，
  `holdout_integrity.day_row` 与
  `holdout_evaluator.complete_days` 均计为完整日，与期望
  序列 210/211 规格矛盾；错日期/伪造全日数据可推进
  ≥13 门。当前积累 0/13、无实际影响。§A「完整判定与
  fetch_holdout/holdout_evaluator 同源日历」表述未提此
  例外（P3）：两处同源同漏，特此更正。
- 修复：两处均要求分钟标签恰为期望序列——提前收盘日
  仅接受 210（09:31–13:00）/211（…13:01）形状，390
  全日形状以 `full_session_shape_on_early_close_date`
  拒绝（evaluator 同步拒绝）；普通日仅接受 390，210
  形状仍拒绝。`times_are_complete` 本为三种精确序列，
  日期-形状交叉校验补齐后无其他形状可计入。
- P3 口径：integrity `complete_counted` 为仅标签完整性
  （不验 OHLC/time_key/退化序列），可与 evaluator 实际
  可评估日不一致、可能高估进度；方向 fail-safe，
  evaluator 为门权威。证据表 note 与模块 docstring
  已注明此区别。
- 回归测试 +3（第24轮测试文件共 12）：提前收盘 390
  拒绝、210/211 接受、普通日 390 接受、普通日 210
  拒绝，两层（integrity + evaluator）均覆盖；证据
  口径注明测试。定向 round24+holdout_evaluator
  18 passed；全量 649 passed（647.78s，exit 0，基线 646+3）。
- 重冻结 47 文件 manifest SHA256
  `cfae057135e91bd4a23ec8c473f12c584c1787d38fb9e21029ae33d853e31945`
  drift={}（取代 46e3dea0…；freeze_round
  round24_audit_early_close_shape；EXPECTED 同步，
  复跑 freeze SHA 不变）。
- holdout 0/13 未看表现，滑点双池 n=0
  INSUFFICIENT_DATA，P8 BLOCKED_HUMAN 0/100，真实环境
  五项 NOT VERIFIED 未执行。系统 NOT DEPLOYABLE；
  P2 修复经独立复审通过前不升级为 PASS。
