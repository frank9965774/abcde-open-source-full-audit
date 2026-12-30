# NVDA Adaptive KDJ 第24轮 P2 修复独立复审报告（2026-12-30，复审方）

复审对象：修复提交 `be39ac846d1a4aa352b4b3abcb9b72b9a509019c`，
针对第24轮审计 PARTIAL 提交 `9e67586` 的新 P2 与 P3×2。
方式：只读审计 + 自写探针（47 项，/tmp 临时脚本，未入仓），
隔离 worktree（detached be39ac8）独立全量回归；未改开发
文件。系统 **NOT DEPLOYABLE**；未连券商、未下单；holdout
未看策略表现；三脏文件未修改未提交；未上传。

## 结论：PASS（第24轮范围，P2 已关闭）

无 P0/P1/P2。审计 P2（提前收盘日全日 390 根形状被
integrity 与 evaluator 计为完整日）两层均已修复且探针
实测一致；P3×2 口径注明属实。保留 P3 一项（fetch 层
同类形状判定未同步，见 §3，fail-safe、不推进门，不阻断
本轮 PASS，建议下轮顺带修复）。策略有效性仍 NOT
VERIFIED（holdout 0/13、滑点双池 n=0 INSUFFICIENT_DATA、
P8 BLOCKED_HUMAN 0/100），真实环境五项 NOT VERIFIED
未执行。

## 1. P2 修复探针（两层一致，47/47）

自写探针同时驱动 `holdout_integrity.day_row` 与
`holdout_evaluator.complete_days`（临时目录构造带正确
time_key、非退化 OHLC 的日文件），逐项结果两层一致：

- 提前收盘日 20271126：390 根拒绝（integrity 原因
  `full_session_shape_on_early_close_date`）；210 根
  （09:31–13:00）接受；211 根（…13:01）接受；缺口、
  乱序、391 根拒绝。
- 普通日 20271129：390 根接受；210 根拒绝（原因
  `early_close_shape_on_non_early_close_date`）；211 根、
  391 根拒绝。
- 假日（20271125 感恩节）390/210 均拒绝；周末
  20271127/28 的 390 拒绝；cutoff 日 20261228 的 390
  拒绝；cutoff 前提前收盘日 20261224 的 210 拒绝；
  当前 ET 日、未来日、当前提前收盘日均不计入。
- 代码核对：两层均先经 `times_are_complete`（仅三种
  精确序列）再做日期-形状交叉校验（<390 须在
  NYSE_EARLY_CLOSE、≥390 不得在 NYSE_EARLY_CLOSE），
  无其他形状可计入 ≥13 门。提前收盘表 post-cutoff
  仅 20271126（20261127/20261224 在 cutoff 前），
  与审计「当前无实际影响」一致。
- 开发方 +3 回归测试（两层矩阵 + 口径注明）存在于
  `validation/test_security_round24.py`，断言与探针
  结果一致，非空转。

## 2. P3×2 口径注明（属实）

- integrity 证据 note 与模块 docstring 均已注明
  `complete_counted` 为仅标签完整性（不验 OHLC/
  time_key/退化序列）、可高估 evaluator 可评估日、
  evaluator 为门权威。探针实测该差异真实存在且方向
  fail-safe：标签完美但退化（常数收盘）或垃圾 OHLC
  的普通日，integrity 计入、evaluator 拒绝。
- 开发报告补记已更正同源表述例外（两处同源同漏、
  修复范围、P3 口径），status/queue/daily/matrix/
  registry 回填一致，均未自称 PASS。

## 3. 保留 P3：fetch 层形状判定未同步

`validation/fetch_holdout.is_complete_day` 仍为纯形状
判定：探针实测提前收盘日 390 根、普通日 210 根均
返回 True。`fetch_holdout.main` 据此落盘并在
DATA_MANIFEST 的 `holdout_days_accumulated` 中计数，
该计数面未做日期-形状交叉校验，开发补记「无其他
形状可计入」严格说仅对 integrity+evaluator 成立。
影响分级 P3 而非 P2 的依据：该计数不被任何门消费
（grep 核实：门权威为 evaluator.complete_days，
integrity 独立重算目录），错形状文件落盘后两层均
拒绝、不能推进 ≥13 门；副作用仅为该日文件已存在
后正确形状 fetch 被「already accumulated」跳过，
损失一个积累日（fail-closed 方向）。建议下轮给
is_complete_day 与 manifest 重数补同一交叉校验或
注明口径。

## 4. Manifest 与 diff 范围

- 独立重算：`build_manifest()` 47 文件，逐文件归一化
  SHA 47/47 与条目一致；序列化 SHA256 = 磁盘
  `FROZEN_SHA256.json` 字节 SHA256 =
  `cfae057135e91bd4a23ec8c473f12c584c1787d38fb9e21029ae33d853e31945`
  = `EXPECTED_MANIFEST_SHA256`；`_drift()={}`；
  freeze_round=`round24_audit_early_close_shape`。
  与开发方声明一致。PASS。
- `git diff 9e67586..be39ac8` 11 文件：安全代码仅
  holdout_integrity（+P2 拒绝分支、docstring/note）、
  holdout_evaluator（+P2 拒绝分支、manifest SHA）、
  freeze_manifest/FROZEN_SHA256（freeze_round 与两条
  哈希）、+3 测试；其余为文档回填。无三脏文件、无
  ALL.txt、无密钥（grep 无命中）。diff 范围干净。

## 5. 全量回归（独立运行）

隔离 worktree（detached be39ac8）独立运行
`.venv/bin/python -m pytest tests validation -q`：
**649 passed，660.60s，exit 0**，与开发方声明
（649 passed，基线 646+3）一致。复审前后主树 HEAD
均为 be39ac8，三脏文件状态未变。

## 分级清单

- P0：无。P1：无。P2：审计 P2 已关闭（两层探针实测）。
- P3（1，保留）：fetch_holdout.is_complete_day 与
  DATA_MANIFEST 计数未做日期-形状交叉校验（§3，
  fail-safe、不推进门，建议下轮修复或注明）。
  审计原 P3×2 已注明/更正，关闭。
- 策略有效性：NOT VERIFIED（0/13、双池 n=0、0/100）。
- 真实环境：五项 NOT VERIFIED，未执行。
- 总体：PASS（第24轮范围），NOT DEPLOYABLE。
