# NVDA Adaptive KDJ Round53 第二独立交叉复核报告（2026-12-31）

## 结论

**PASS（conditional，无 P0/P1/P2；新 P3×2 + 已披露残余确认）。NOT DEPLOYABLE。**

- 复核对象：开发 commit `7984392`（基线 `5b5123e`，Round52 audit+crosscheck P2×2 conditional）。
- 方法：隔离 worktree detach `7984392`（`/tmp/r53x`），自写探针用与开发/并发审计不同的方法复核，不轻信任何报告数字；所有数字为本探针实测。
- Round52 两个 P2 均确认修复且未放松 H3、未改变冻结口径；真实 H1–H4 仍为 NO-GO 直到协调确认（首日身份、官方日历全区间核对、显式授权），本 PASS 不构成运行授权。
- 隔离遵守：只在本项目；未碰 V2/V3.6/券商/订单/网络行情；holdout 只计数未读（本地数据 max `20261228`），未读 >20261228；真实 `experiments/round51_oos/CLAIM.json` 与 `results.json` 全程不存在、未创建；四脏文件未碰；合成评估全部 2099 SYNTHETIC 写 /tmp。
- P8 人工标签 0/100、真实滑点 n=0、holdout 2/13 count-only，维持 NOT DEPLOYABLE。

## P2-1：H3 gap-fault replay —— 状态等价（非只 label）确认修复

不同方法：分段随机游走合成日（与开发正弦合成不同生成器），8 种子 × 缺 1/2/3/5/10 根随机位置 + 每种子多缺口（3/4/6/9 根 ×4 处）+ 边缘位置（at=1/2/5/28/29/30/31/100/380/388）+ 连续缺口（隔 1 根）+ 无缺口，共 **60 例、22976 根、fault 根 68**。

| 检查 | 结果 |
|---|---|
| replay label vs 真实引擎增量 stream | mismatch **0 / 22976** |
| replay 内部状态 vs 引擎内部状态（`current/pending/pending_count/dwell/unknown_streak`，settrace 捕获 replay 每根状态） | mismatch **0 / 22976** |
| 真实引擎逐根前缀全量重算（每前缀新建引擎从头喂入，10 日）vs 增量 label+状态 | mismatch **0 / 3838** 前缀 |
| `truncation_check` mismatch_total（60 例合计） | **0** |
| 负对照：replay 不建模 fault（Round52 旧行为） | label mismatch 224、状态 mismatch 2515（探针敏感、非恒真） |
| fault 发生在已 UNKNOWN 且 dwell>0（5 例） | dwell 不递增、不重置（例 dwell 18→18、4→4、1→1），unknown_streak 清 0，与引擎 `_switch` 语义一致 |

判定：pending 清除、dwell 不递增且仅 label 变化时重置、unknown_streak 清零，状态级与 `RegimeRecognitionEngine.update` fault 分支等价；缺 1/2 根（≤180s）不 fault、缺 ≥3 根 fault，边界正确。H3 未放松（负对照仍被检出）。

## P2-2：供给连续性 —— 漏供变体全拒绝（claim 前、compute=0）

自写供给构造器（日历真值合成、compute 计数器包裹 `_evaluate_days`）：

| 变体 | 结果 |
|---|---|
| 漏首日后第 2 个 FULL（20990105） | REFUSED `supply_continuity_missing_full_days:20990105`，compute=0，无 claim 文件 |
| 漏第 26 完整日前一 FULL（20990206） | REFUSED 列明缺失，compute=0，无 claim |
| 供给含 27+（28 完整日）且漏入选窗内 FULL（20990126） | 仍 REFUSED 列明，compute=0（多供不能掩盖窗内漏供） |
| 漏第 26 完整日**之后** FULL 且多供 2 日 | EVALUATED，`extra_complete_days_beyond_26=[20990211,20990212]` 披露；窗口未受影响，符合设计 |
| EARLY_CLOSE 冒充完整日（20991127 供 380/385/390 根） | 均 REFUSED `nyse_early_close_counted_complete`，compute=0 |
| EARLY_CLOSE 缺席 / 供 210 根不完整 | EVALUATED，early 日不入选，符合设计 |
| 漏 FULL（20991130）+ 以 early-close 不完整日填充区间 | REFUSED 列明 20991130，compute=0 |
| FULL 日供不完整 210 根（非漏供） | EVALUATED，不计完整日、不平移窗口口径正确 |
| HOLIDAY / WEEKEND 供不完整日 | REFUSED `nyse_holiday_not_trading_day` / `weekend_date_not_trading_day` |
| 跨年真实模式元数据漏供（2026→2027，漏 20270104） | REFUSED 列明；真实 claim 未创建 |
| 供给整体晚起一天（首日身份伪造） | `check_gates` 无理由——模块内不可证，已在 README/evaluator 明示为协调确认项（残余确认，非新缺陷） |

### 日历 2022–2028 抽查

独立已知 NYSE 日期 28 项（Good Friday 2022-04-15…2028-04-14、Juneteenth 观察 2022-06-20/2027-06-18/2028-06-19、Jul/Christmas 观察相邻提前收盘 2022-07-01/2022-12-23/2023-12-22/2026-07-02/2027-07-02/2027-12-23/2028-12-22、感恩节次日等）**mismatch 0**。逐年计数：holidays 2022=9、2023=10、2024=10、2025=10、2026=10、2027=11（含 2027-12-31 新年观察）、2028=9；early closes 每年 3。已披露残余确认：2026-12-31、2027-12-30 仍判 FULL（New Year/Juneteenth 相邻提前收盘未加），靠协调官方日历全区间核对兜底。

## P3 项复核

### 移位复制（P3-a）
- 移位 +1 分钟 + volume×7：REFUSED `duplicate_day_content`，compute=0。✓
- 仅 volume 不同：REFUSED。✓
- **新 P3-1（近重复复制残余）**：截断复制不等长（原 390 根 vs 尾截 385 根、头截 385 根 09:35 起）与单根 close 改 0.01，均 **EVALUATED** 未检出。序列哈希只防完全相同 OHLC 序列（含移位/volume 差异），不防近重复。未违反其声明口径（"identical OHLC content"），且数据伪造属协调/所有者信任边界，故 P3 非 P2；建议真实运行前协调侧做供给日重叠相似度人工核对，或后续轮加近重复检测。

### claim_status 路径变体（P3-c）
symlink 目录入真实目录、symlink 文件指向真实 results、`..` 穿越入真实目录、synthetic 指向真实目录本身：均 `INVALID/synthetic_path_in_real_oos_dir`；synthetic evaluate 经 symlink 入真实目录 REFUSED、compute=0、真实目录无文件写入。真实模式 `..` 解析回默认路径、symlink 文件解析回默认：`NO_CLAIM`（解析恒等，正确）；真实模式 tmp 路径 `INVALID/non_default_real_path`；None 双模式 `INVALID/result_path_required`；合法 synthetic tmp `NO_CLAIM`。✓

### 成本网格独立重模拟（P3-d）
自写独立模拟器（冻结规格：次根 open 入场、20000 名义、TP+0.30%/SL-0.25% SL 优先、death-cross、max60、EOD、逐笔分舍入），三分割 × 0/2/3/5/10/20bp + 费用翻倍，n 与 expectancy 与 results53 **逐档精确一致**：pooled 83 笔，0bp 14.82 / 2bp 6.84 / **3bp 2.85（线性显示 2.86，差 -0.00019 raw）** / 5bp -5.12 / 10bp -25.07 / 20bp -64.96，费用翻倍 2.64；train 63 笔 3bp 0.32、validation 20 笔 3bp 10.83。各档 n 不变（83/63/20），resim−linear 均 ≤0.0008 美元。✓

### Bootstrap 零交易日（P3-e）
构造验证：2 交易日（+10×5、-5×5）+2 零日，cluster days=4、zero_trade_days=2，CI [-5.00, 10.00] 与 4^4=256 全枚举精确分位一致，share_positive 探针 0.5693 vs 枚举精确 0.5742（抽样差）。重复 all_dates 去重、交易日不在 all_dates 时补入，均正确。1 交易日+19 零日：CI [0.00, 20.00]、share_positive 0.634（空重抽样记 0.0 的已披露约定，解释时注意）。old-20 pooled CI [-1.11, 15.65]、days=20、zero=0，与 Round52 数值不变、跨零。✓

### Import 闭包动态边界（P3-f）
闭包 11 文件（round53/52/calendar/evaluator/evidence/round49/recognition/kdj/bars/scoring/__init__），banned_anywhere=[]，lazy 仅 `corecap/evidence.py: execution.paper/market_data.feed/monitoring.health`（列明未跟随）。闭包内动态调用（`__import__/eval/exec/import_module`）扫描 **0**；子进程实际导入 evaluator+round53 后 execution/monitoring/market_data.feed/socket/subprocess/requests 均未加载（urllib 为 stdlib 传递加载，非项目导入）。相对导入变体（`from . import b`、`from .b import x` 指向 banned）正确检出。
- **新 P3-2（闭包工具盲区）**：顶层 `try: import socket`、`if True: import subprocess`、类体内 `import socket` 三变体均未跟随、未列入 lazy、banned=[]（假阴性）；动态 importlib 变体亦未检出（此项已披露）。实际闭包文件内此类形态仅 4 处 main-guard `import sys`，无 banned 实质风险，故 P3 证据工具健壮性问题；建议后续轮把顶层 If/Try/ClassDef 内导入纳入跟随或列明。

## RF_low 数字独立聚合

独立模拟器聚合与 results53 精确一致：train 63 笔 net +271.57 exp +4.31 PF 1.2088 win 0.5238；validation 20 笔 net +296.46 exp +14.82 PF 2.3034 win 0.6000；pooled 83 笔 net +568.03 exp +6.84 PF 1.3717 win 0.5422。信号质量分桶（sep/dev/age）交易数和均 =83、crosses 和均 =87，矩阵完整无选择。5bp pooled -5.12 成本脆弱、CI 跨零，结论维持探索性、未证盈利。✓

## 测试与可复现

- 定向：`tests/test_round53.py` **26 passed**（35.08s）；`tests/test_round52.py + test_round51.py` **41 passed**（40.19s），隔离 worktree 内运行，exit 0。
- results 重跑字节一致：round53 `c49c829d…`、round52 `7de206f6…`，`cmp` 均 BYTE_IDENTICAL，exit 0。
- manifest：55 文件，SHA `f77b7b1c…` 与 EXPECTED 一致，drift={}（只读复算，未重冻结）。
- 全量未在本复核重跑：并发审计正隔离全量运行（CPU 争抢，load ~4.7），按任务口径以定向+results 重跑+manifest 为准；开发自报全量 1212 passed 未轻信、亦未独立确认，待并发审计结果。
- 真实 CLAIM/results 全程不存在（探针前后均核）；holdout 未读。

## 判定汇总

| 级别 | 项 |
|---|---|
| P0/P1 | 无 |
| P2 | 无（Round52 P2-1/P2-2 均状态/变体级确认修复） |
| 新 P3 | P3-1 近重复（截断/单 tick）复制未检出；P3-2 import 闭包顶层条件/try/类体导入盲区（实际文件无 banned） |
| 残余确认 | 首日身份协调确认；New Year/Juneteenth 相邻提前收盘未覆盖；27+ 内容不校验只记日期；bootstrap 空重抽样记 0.0 约定 |

**PASS conditional**：无 P0/P1/P2。真实 H1–H4 运行仍须协调显式授权 + 首日身份确认 + 官方 NYSE 日历全区间核对后才可一次性执行；P3 两项建议后续轮处理或在运行前人工兜底。**NOT DEPLOYABLE**（真实滑点 n=0、P8 0/100、holdout 2/13、策略未证盈利）。
