# Holdout 进度报告（2026-12-30 第26轮）

状态：**1/13**，`NOT_EVALUATED_ACCUMULATION_ONLY`，
`performance_looked_at=false`。未看策略表现、未调参、未看 OHLC
统计、未插值、未合成。门：≥13 完整日 + 主组 n≥30 一次性评估
E1-E25，未达门不评估。NOT DEPLOYABLE，不连券商、不下单。

## 第26轮核实

- 开发方正常积累路径实跑
  `.venv/bin/python -m validation.fetch_holdout` exit 0：
  today_et=20261230（当前 ET 日未结束），
  written_new_days=[]，skipped 仅 20261228 cutoff 与
  20261229 already accumulated，holdout_days_accumulated=1。
- 独立审计只读计数：sigpurify `holdout_status()` 默认路径
  accumulated=1/13，唯一日 nvda_20261229_1m.csv 390 根
  complete=True，evaluation=NOT_READY，evaluated=False。
- 已积累日：20261229，390 根 09:31–16:00 ET，重复0、缺口0，
  SHA256 `8cb3ea6f4bde77f394befcf0ccdfa7f7b07361b5b9dd19f16e6ce0f0bb97ba5d`
  （37782 B，权威 holdout 目录不在 git 内）。
  DATA_MANIFEST.json SHA256
  `71c38a7cc93a952c956656be21d16d66e0c8e1bb64e1c6da6f32ed787ca0eca8`，
  files[0].sha256 与落盘文件一致。
- 20261228 为 cutoff 排除，20261230 当前 ET 日未结束未落盘。

## Yahoo 量质量披露口径

数据源 `source=yahoo_chart_api_volume_zeroed_unreliable`：
Yahoo chart API 的 volume 置零、不可靠，不得用作量能依据；
`yahoo_dropped_null_bars=1`（积累写入时披露）。完整性只认
分钟标签连续性（390 根普通日 / 210·211 根提前收盘日）与
evaluator 门权威校验，不以 Yahoo volume 判断完整或质量。

## 计数口径（第26轮修复后）

四计数面（fetch DATA_MANIFEST 重数 / sigpurify holdout_status /
holdout_integrity / holdout_evaluator 闸门）统一：规范
YYYYMMDD 戳（恰 8 位 ASCII 数字且真实日期）+ 恰
`nvda_YYYYMMDD_1m.csv` 文件名 + 普通非 symlink 文件 + 同日去重。
integrity complete_counted 仅标签口径，可高估 evaluator
可评估日；evaluator complete_days 为门权威（fail-safe）。

冻结 manifest（第26轮）：`2cc593e89079cf3027cde8923b5f6ba94e5aec7d8ecb789786463cc4d7489e4c`，
47 文件，drift={}，freeze_round=round26_canonical_stamp_counting_p3。
真实环境五项 NOT VERIFIED。策略有效性 NOT VERIFIED，
**NOT DEPLOYABLE**。
