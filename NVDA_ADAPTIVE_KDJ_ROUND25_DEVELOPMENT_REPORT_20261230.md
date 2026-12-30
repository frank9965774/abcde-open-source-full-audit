# NVDA Adaptive KDJ 第25轮开发报告（2026-12-30，开发方）

基线：HEAD `fdf618d`（第24轮复审 PASS，649 tests），manifest
`cfae057135e91bd4a23ec8c473f12c584c1787d38fb9e21029ae33d853e31945`，
baseline `46891d5c09ff58b2b36665b03bb6640e25d5dabbbe5ff4eb0f4516766427a69e`。
三脏文件（M ALL.txt、?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、
?? docs/label_replacement_record.md）未碰未提交。
系统 **NOT DEPLOYABLE**；不连 V2/Longbridge/券商、不下单、不改四正式
V3.6、不部署不购买不删数据；真实环境五项 NOT VERIFIED 未执行。
本轮不自称审计 PASS，待独立审计。

## 1. 第24轮审计闭环（正式记录）

### 1.1 原始漏洞
第24轮审计（9e67586，PARTIAL）新 P2：提前收盘日（如 20271126，
期望 210/211 根 09:31–13:00/13:01）出现全日 390 根形状时，
`holdout_integrity.day_row` 与 `holdout_evaluator.complete_days`
均计为完整日。错日期/伪造全日数据可推进 ≥13 完整日门。当时
holdout 0/13、下一个 post-cutoff 提前收盘日 20271126，无实际影响。

根因：两层都只做了单向交叉校验（<390 形状须在提前收盘表内），
漏了反向（≥390 形状不得在提前收盘表内）。

### 1.2 最小复现（修复前失败，本轮实测）
方法：`git worktree add --detach /tmp/r24pre 9e67586` 临时副本
（修复前代码），构造 09:31–16:00 共 390 个分钟标签驱动
`day_row("20271126","20271129",full)`，实测输出：

```
pre-fix integrity early-close 20271126 full390 counted= True []
pre-fix integrity normal 20271129 early210 counted= False
  ['early_close_shape_on_non_early_close_date']
```

即修复前提前收盘日 390 被计入（漏洞成立），普通日 210 已被拒
（单向校验存在）。临时 worktree 用后已移除，未改主树。

### 1.3 修复文件位置（be39ac8 diff）
- `validation/holdout_integrity.py`：`day_row` 新增
  `full_session_shape_on_early_close_date` 拒绝分支；模块
  docstring 与证据 note 注明 complete_counted 仅标签口径。
- `validation/holdout_evaluator.py`：`complete_days` 新增
  `len(times) >= 390 and stamp in NYSE_EARLY_CLOSE: continue`。
- `validation/test_security_round24.py`：+3 回归测试（两层矩阵
  + 口径注明）。
- manifest 重冻结 cfae0571（freeze_round
  round24_audit_early_close_shape），其余为文档回填。共 11 文件。

### 1.4 修复后通过（本轮复测 + 独立复核证据）
本轮在当前代码复测：`day_row("20271126",…390)` →
`complete_counted=False`，原因
`full_session_shape_on_early_close_date`。
独立复核证据：第24轮复审（fdf618d）自写探针 47/47 两层一致
（提前收盘 390 拒、210/211 受，普通日 390 受、210/211 拒，
假日/周末/cutoff/当前/未来/缺口/乱序/391 永不计入），隔离
worktree 全量 649 passed（660.60s，exit 0），manifest 独立
重算 47/47 = cfae0571、drift={}。报告
NVDA_ADAPTIVE_KDJ_ROUND24_REAUDIT_REPORT_20261230.md。

### 1.5 P2/P3 正式关闭判定
- P2（提前收盘 390 误判）：**CLOSED**（复审 PASS 确认）。
- 审计原 P3×2（integrity 仅标签口径、同源表述例外）：
  **CLOSED**（注明/更正属实，复审确认）。
- 复审保留 P3 一项：`fetch_holdout.is_complete_day` 与
  DATA_MANIFEST 计数仍纯形状判定（提前收盘 390、普通日 210
  均 True），fail-safe 不推进门。本轮 §2 修复，待独立复审
  确认关闭（开发方不自称关闭）。

## 2. 本轮代码审计与修复（审计先行，自写探针攻击）

探针（/tmp 临时脚本，未入仓）攻击面与结果：

| 面 | 攻击 | 修复前 | 修复后 |
|---|---|---|---|
| fetch 日期-形状 | 提前收盘390/普通210/假日390/周末390/无效日期20271340/超日历20280103 | 全部 True（漏洞） | 全部 False；提前210/211、普通390 True |
| fetch 标签 | 缺口/重复分钟/乱序 | False | False |
| integrity | 提前收盘390 | False（be39ac8已修） | False |
| evaluator | 提前390/普通210/假日/周末/未来日 | 拒 | 拒 |
| evaluator 异常行情 | high<low、NaN close、负价、常数收盘退化、空 volume | 拒 | 拒 |
| evaluator time_key | +1h 时区错位、重复分钟 key | 拒 | 拒 |
| 滑点记录 | 无时区时间戳、quote>submit、fill<submit、交叉报价、NaN 价、bool/负 qty、缺订单ID | 拒 | 拒 |
| 未来泄漏 | post-cutoff E23 记录直调 guard | 拒 | 拒 |

除保留 P3 外未发现其他真实问题，未为测试数改代码。

### 2.1 保留 P3 修复（最小修复）
根因：NYSE 日历表定义在 holdout_evaluator，而 evaluator import
fetch_holdout，fetch 层无法复用日历（循环 import），故停留在
纯形状判定；sigpurify_p1_fixes.holdout_status 计数面同类
（本轮探针/grep 新发现，同一 P3 类）。
修复：
- `validation/fetch_holdout.py`：NYSE_HOLIDAYS /
  NYSE_EARLY_CLOSE / CALENDAR_MAX_YEAR 移至此处为单一数据源
  （含原审计更正注释）；`is_complete_day` 改日期-形状校验
  （有效日期、交易日、超日历 fail-closed、<390 仅提前收盘日、
  ≥390 不得提前收盘日）；`main` 磁盘重数改用同一
  `is_complete_day`，DATA_MANIFEST 不再计错形状文件。
- `validation/holdout_evaluator.py`：日历表改 import 自
  fetch_holdout（同名再导出，行为不变）。
- `validation/holdout_integrity.py`：日历改 import 自
  fetch_holdout（单一数据源）。
- `validation/sigpurify_p1_fixes.py`：holdout_status 改用
  `is_complete_day`。
- `validation/test_sigpurify_p1_fixes.py`：旧断言把 20261231
  （普通全日）早期形状当完整——正是形状判定旧口径，改正为
  20261231 早期形状拒绝、20271126 早期形状接受。
- 新增 `validation/test_security_round25.py` 7 测试：fetch
  矩阵、无效/缺口/重复/乱序、三面（fetch/integrity/evaluator）
  同矩阵一致、日历单一数据源（is 同一对象）、重数源码锁定、
  滑点双池空+压力模型冻结、P8 包完整性。

定向：round25 7 passed；round25+24+sigpurify+evaluator+
unified_slippage 40 passed（重冻结后）。重冻结前 evaluator
5 测试 BLOCKED_PROTOCOL_DRIFT 为预期（冻结文件已改未重冻结），
重冻结后 drift={} 全过。

## 3. 策略验证（只读，不看表现）
- Holdout：0/13，详见 HOLDOUT_PROGRESS_REPORT_20261230.md。
  重要披露：20261229 已是过去交易日、只读 fetch 形状完整
  390/390，但本轮按任务只读边界未运行积累写入，磁盘无该日
  文件，故计数仍 0/13；下一次 fetch_holdout 积累运行应在
  Yahoo 窗口内落盘该日（届时 1/13），不得把本轮 0/13 解读
  为该日缺失。
- 滑点双池：REAL/PAPER_DEMO n=0，INSUFFICIENT_DATA，详见
  REAL_PAPER_DEMO_SLIPPAGE_REPORT_20261230.md。
- P8：BLOCKED_HUMAN 0/100，详见
  P8_BLIND_LABEL_STATUS_20261230.md（含 frank 入口说明）。

## 4. 全量测试与 manifest
全量 `.venv/bin/python -m pytest tests validation -q`：
656 passed（656.29s，exit 0；基线 649 + 本轮新增 7）。
manifest 重冻结 47 文件，freeze_round
`round25_fetch_date_shape_p3`，SHA256
`916af22fe61c16c8ce8a7e1684fead5736c3f7760488c2544de5bb10864decde`
（取代 cfae0571），drift={}，逐文件校验见
ROUND25_MANIFEST_SHA256_20261230.txt（47/47 OK）。

## 5. 状态
holdout 0/13 未看表现未调参；滑点 n=0 INSUFFICIENT_DATA；
P8 BLOCKED_HUMAN 0/100；真实环境五项 NOT VERIFIED 未执行；
NOT DEPLOYABLE。待独立审计，不自称 PASS。未上传 GitHub
（协调者统一上传）。
