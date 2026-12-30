# NVDA Adaptive KDJ 第24轮独立审计报告（2026-12-30，审计方）

审计对象：开发提交 `7dd0d5cbf209b882e79f7f49f53f023c37a9a65d`，
开发报告 `NVDA_ADAPTIVE_KDJ_ROUND24_STRATEGY_VALIDATION_REPORT_20261230.md`。
基线：第23轮 manifest `46891d5c…`。方式：只读审计 + 自写探针
（61 项），未改开发代码。系统 **NOT DEPLOYABLE**；未连
V2/Longbridge/券商、未下单、未改四正式 V3.6、未部署未购买
未删数据；holdout 未看策略表现；三脏文件未修改未提交。

## 结论：PARTIAL（第24轮范围）

无 P0/P1。**新 P2 一项**（提前收盘日全日形状被计为完整日，
见 §2），P3 两项。quote_ts 修复、manifest、P8、报告分级
均核实属实。策略有效性仍 NOT VERIFIED（holdout 0/13、
滑点双池 n=0、P8 0/100），真实环境五项 NOT VERIFIED 未执行。

## 1. Manifest 与 diff 范围

- 独立重算：`build_manifest()` 47 文件，序列化 SHA256 =
  磁盘 `FROZEN_SHA256.json` 字节 SHA256 =
  `46e3dea05576fb9f5ce63e6588778fe56cfe081a9dc53020c1416af5d60795a7`
  = `EXPECTED_MANIFEST_SHA256`；47/47 归一化 SHA 与条目一致；
  `_drift()={}`。与开发方声明一致。PASS。
- `git diff 7c72003..7dd0d5c` 21 文件：无三脏文件、无
  ALL.txt 内容、无密钥（grep 仅命中脏文件名提及与既有
  token 参数名）。安全代码改动最小属实：
  `slippage_calibration.py` quote_ts 必填+因果序+年龄分布、
  `holdout_guard.py` 一行加 quote_ts 字段、
  `freeze_manifest.py`/`holdout_evaluator.py` 各一行
  freeze_round/manifest SHA；其余为新工具、证据、说明、
  文档回填与测试夹具补 quote_ts。PASS。

## 2. holdout_integrity.py（探针实测）

- 只数根数/标签属实：`_on_disk_times` 只取 `time_et` 列；
  探针以垃圾 OHLC/量能构造完整标签日，输出 JSON 不含
  OHLC 值、无任何价格统计。`fetch_times_only` 只保留
  日戳+分钟标签。永不插值。
- 判定探针：完整过去日计入；缺口（missing 披露）、重复、
  乱序、空文件、无文件、cutoff 日（20261228）、当前 ET 日、
  周末、假日、非提前收盘日 210 根形状、symlink 日文件、
  仅 fetch 未落盘——全部不计入。提前收盘日 210/211 根计入。
- 证据 JSON 与工具重算逐行一致（20261228/29 各 390 连续、
  不计入原因一致）；0/13 口径属实，磁盘 holdout 目录仅
  DATA_MANIFEST.json、无日文件；不完整日不计入属实。
- **P2（新）**：提前收盘日（如 20271126）若出现全日
  390 根形状，`day_row` 计为 complete_counted=true，
  与模块 docstring「标签须恰为期望序列（210/211）」矛盾；
  `holdout_evaluator.complete_days` 同样放行（len>=390
  时无提前收盘检查）。错日期/伪造的全日数据可推进
  ≥13 门。当前无实际影响（下一提前收盘日 2027-11-26，
  积累 0/13），但须在该日前修复两处并加测试。
- P3：完整性工具只验标签不验 OHLC/time_key/退化序列，
  其 complete_counted 可与 evaluator 实际可评估日不一致
  （方向 fail-safe：evaluator 为门权威，不会提前评估；
  但证据表可能高估进度）。建议证据注明此区别。

## 3. 滑点 quote_ts（探针实测）

- 因果链 signal≤quote≤submit≤fill 攻击全拒：缺失、None、
  bool、NaN、int epoch、naive、垃圾字符串、quote<signal、
  quote>submit、quote>fill、时区换算后乱序——均 ValueError。
  等号边界接受，quote_age_at_submit_ms 正确（1000ms 探针）。
- 无隐藏新鲜度阈值属实：27 天旧 quote 被接受且年龄如实
  进入 pool 分布（max=2332802000ms），供审计判断。
- guard post-cutoff quote_ts 全拒：ET 日期、Z 换算跨日、
  naive、bool、NaN、inf、epoch 秒/毫秒、datetime；
  cutoff 日内 quote 放行；SIMULATED_MODEL 记录的
  post-cutoff quote_ts 同样被 guard 拒（validate 短路
  仅因该池被排除统计）。
- 双池 n=0 INSUFFICIENT_DATA 属实；`calibrate([])` 与
  结果 JSON pools 逐项一致；posthoc 极值字段仍被丢弃、
  不入统计。滑点校准本身 INSUFFICIENT_DATA/NOT VERIFIED。

## 4. P8

pack 100 样本 human_label 全 null，模板 100 行全空；
样本字段无 prediction/model_label/future_return/pnl/
signal 等答案/模型倾向字段（features 仅窗口内量）；
说明文档不含未来信息（grep 命中均为否定声明）；
`validate` ok，`validate-labels` BLOCKED_HUMAN
labeled=0/100 exit 2，与报告一致；pack SHA256
`789ef2f5…` 与说明一致。PASS（材料），标注 BLOCKED_HUMAN。

## 5. 真实环境与报告分级

五项（容器/共享卷/VM 替换/常驻/断电）在计划文档中全部
NOT VERIFIED，本轮仅补顺序/三时钟/种子登记/证据保留，
未执行属实。开发报告区分代码安全/策略有效性/真实环境
可靠性，未自称 PASS，数据不足未冒充通过亦未记代码 FAIL。
分级诚实。P3：开发报告 §A「完整判定与 evaluator 同源」
未提 §2 P2 的提前收盘全日形状例外（两处同源同漏）。

## 6. 全量回归（独立运行）

隔离 worktree（detached 7dd0d5c）独立运行
`.venv/bin/python -m pytest tests validation -q`：
**646 passed，921.43s，exit 0**，与开发方声明一致。

注：首次主树全量运行中途有并发进程修改冻结文件
（04:47 UTC，holdout_evaluator/integrity 未提交改动），
致 42 项 BLOCKED_PROTOCOL_DRIFT 失败（604 passed，
486.24s）——非 7dd0d5c 本身问题，已改隔离 worktree
在该提交上重跑，结果如上。

## 分级清单

- P0：无。P1：无。
- P2（1）：提前收盘日全日 390 根形状被 integrity 与
  evaluator 计为完整日（§2），须修复+测试后复审。
- P3（2）：integrity complete 与 evaluator 可评估口径
  差异未在证据中注明；开发报告同源表述未提 P2 例外。
- 策略有效性：NOT VERIFIED（0/13、双池 n=0、0/100）。
- 真实环境：五项 NOT VERIFIED，未执行。
- 总体：PARTIAL，NOT DEPLOYABLE。P2 修复并独立复审
  通过前不升级为 PASS。
