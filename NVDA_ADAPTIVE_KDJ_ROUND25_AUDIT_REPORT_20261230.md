# NVDA Adaptive KDJ 第25轮独立审计报告（2026-12-30）

## 结论：PASS（第25轮范围；无 P0/P1/P2；新发现 P3 一项，见下）

审计对象：开发提交 `4c942c7`（保留 P3 修复：NYSE 日历表移
`fetch_holdout` 单一来源、`is_complete_day` 日期-形状校验、
DATA_MANIFEST 重数 + sigpurify `holdout_status` 同校验、+7 测试）
及 holdout 落盘提交 `458aac7`（20261229 落盘，1/13）。
开工与收尾 HEAD 均为 `458aac7`，审计期间 HEAD 无并发
提交；三脏文件未入两提交、本审计未碰（其中
`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 体积在审计期间被外部
进程改动，与本审计无关，如实披露）。
完全隔离：未碰 V2/四版本/formal executor/systemd/正式 DB，
不连券商、不下单、不付费；未看 holdout 表现、未调参。

系统仍 **NOT DEPLOYABLE**。本 PASS 只覆盖第25轮改动与
holdout 落盘计数，不证明策略盈利、不解除任何闸门。

## 1. diff 审查

- `4c942c7`：20 文件（代码 6：fetch_holdout / holdout_evaluator /
  holdout_integrity / sigpurify_p1_fixes / freeze_manifest /
  FROZEN_SHA256.json，测试 2，报告/状态/矩阵/注册表 12）。
  日历表从 evaluator 原样移入 fetch_holdout（20 假日 + 3 提前
  收盘，内容逐字一致，含 2027-12-31 开市、2027-07-02 全日
  两处既有审计更正），evaluator/integrity 改为 import；
  `is_complete_day` 新增日期-形状校验；main 重数与
  `holdout_status` 改走同一校验。无占位/假实现/未来函数
  （校验只用 stamp/today/分钟标签，不读未来数据）。
- `458aac7`：5 文件，仅状态/队列/日报/进度报告/完整性证据
  JSON 计数更新，无代码改动。
- 密钥扫描：两提交 diff 无 api_key/secret/token/password/
  私钥/GitHub token 等命中；三脏文件不在任一提交内。

## 2. 三面一致探针（自写，隔离 worktree @458aac7）

主矩阵 27 例 × 3 面（`fetch_holdout.is_complete_day` /
`holdout_integrity.day_row` / `holdout_evaluator.complete_days`）
= 81 判定，全部与期望一致、三面互相同意：

- 提前收盘日 20271126：390 拒、210 收、211 收；
- 普通日：390 收、210/211 拒（含 20261231 全日 390 收、
  210 拒；20271231 开市全日 390 收）；
- 假日（20271125、20270101）、周六/周日、cutoff 20261228
  及之前、当前日、未来日、超日历 20280103（390 与 210
  均拒）全部拒；
- 缺口、重复分钟、乱序、391 根、空、提前收盘日缺口全拒。

单一来源：`NYSE_HOLIDAYS`/`NYSE_EARLY_CLOSE` 在三模块为同一
对象（`is` 成立，20/3 项，无重叠）；全仓定义处仅
`validation/fetch_holdout.py:65/74/79` 一处，无第二套漂移。
DATA_MANIFEST 重数与 `holdout_status` 与三面同口径：两者
均调用 `is_complete_day`（源码核实），且实测当前计数一致
（见第 3 节，均为 1）。

### 新发现 P3（计数面畸形 stamp；闸门 fail-safe，不阻断 PASS）

- 7 位畸形 stamp `"2027112"` 被 `strptime("%Y%m%d")` 解析为
  2027-11-02，`is_complete_day` 与 `day_row` 均判完整
  （True）；evaluator 因 time_key 与 stamp 字符串不一致拒绝，
  ≥13 日闸门不受影响。手放文件 `nvda_2027112_1m.csv`
  （390 根正确标签）会被 DATA_MANIFEST 重数与
  `holdout_status` 多计 1 日（计数面高估，fail-safe 方向
  与既有 label-only P3 同类）；`nvda_20271129_extra_1m.csv`
  同理（recount/sigpurify 取 `split("_")[1]`，evaluator
  要求恰 3 段而拒绝）。
- `day_row` 对真正无效 stamp（20271340、20270230、garbage
  等 7 例）抛 `ValueError` 而非返回 counted=False；
  fetch/evaluator 均拒。`build_table` 只生成合法 stamp，
  生产路径不触发；属 API 一致性问题，fail-closed。
- 建议下一轮：`is_complete_day`/`day_row` 加 stamp 长度
  =8 且纯数字校验、文件名恰 3 段校验，并补测试。本轮
  实际落盘文件命名合法，计数 1/13 不受影响。

## 3. holdout 1/13 落盘核对（只数根数/标签/SHA，未看 OHLC 表现）

- 权威目录仅两文件：`nvda_20261229_1m.csv`（37782 B）+
  `DATA_MANIFEST.json`。
- CSV：390 根，标签恰 09:31–16:00 连续序列，重复 0，
  SHA256 `8cb3ea6f4bde77f394befcf0ccdfa7f7b07361b5b9dd19f16e6ce0f0bb97ba5d`，
  与 DATA_MANIFEST `files[0].sha256` 一致；
  DATA_MANIFEST 本身 SHA256
  `71c38a7cc93a952c956656be21d16d66e0c8e1bb64e1c6da6f32ed787ca0eca8`，
  `holdout_days_accumulated=1`、`written_new_days=["20261229"]`、
  skipped 仅 20261228 cutoff、`NOT_EVALUATED_ACCUMULATION_ONLY`。
- cutoff 日 20261228、当前 ET 日 20261230 均无落盘文件、
  未计入；完整性证据 JSON counted=[20261229]、1/13 与
  磁盘一致。`holdout_status` 只读实测 accumulated=1、
  evaluation=NOT_READY、evaluated=false。

## 4. manifest 独立重算

只读 `build_manifest()` 重算：47 文件，渲染 SHA =
磁盘 FROZEN_SHA256.json SHA = evaluator 常量
`916af22fe61c16c8ce8a7e1684fead5736c3f7760488c2544de5bb10864decde`，
`_drift()` = `{}`。47/47 一致。

## 5. 全量测试独立复跑

隔离 worktree（detached @458aac7，主树脏文件不参与）：
`.venv/bin/python -m pytest tests validation -q`
→ **656 passed in 968.71s，exit 0**（开发方自报 656 一致；
耗时差异为审计机负载）。无失败、无跳过异常。

## 6. 状态口径核对（诚实项）

- holdout **1/13**，NOT_EVALUATED，未看表现、未调参；
  ≥13 日门未达，单日数据不证明任何盈利。
- 滑点 REAL/PAPER_DEMO 双池 **n=0，INSUFFICIENT_DATA**；
  2/5/10bp 仅冻结假设演示，非校准。
- P8 **BLOCKED_HUMAN 0/100**，标签全空，等 frank 盲标。
- 真实环境五项 **NOT VERIFIED**，未执行。
- **NOT DEPLOYABLE**；不连券商、不下单、不真钱。

## 问题清单

- P0：无。P1：无。P2：无。
- P3（新）：畸形 stamp/文件名计数面高估 + `day_row` 无效
  stamp 抛错（第 2 节）；闸门 fail-safe，建议下轮修复。
- 保留 P3（既有）：integrity label-only 计数可高于
  evaluator 可评估日，evaluator 为闸门权威，已披露。
