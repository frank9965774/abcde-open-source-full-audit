# Holdout 进度报告（2026-12-30，积累写入后）

状态：**1/13**，`NOT_EVALUATED_ACCUMULATION_ONLY`，
`performance_looked_at=false`。未看策略表现、未调参、未看 OHLC
统计、未插值、未合成。门：≥13 完整日 + 主组 n≥30 一次性评估
E1-E25，未达门不评估。NOT DEPLOYABLE，不连券商、不下单。

## 本次积累写入（正常积累路径）

命令：`.venv/bin/python -m validation.fetch_holdout`
（2026-12-30T05:55:52Z，today_et=20261230，exit 0）。
输出：`written_new_days=["20261229"]`，
`holdout_days_accumulated=1`，
`evaluation_status=NOT_EVALUATED_ACCUMULATION_ONLY`；
skipped 仅 20261228（390 根，cutoff/incomplete/current-day，
cutoff 排除）。20261230 为当前 ET 日未结束，未落盘。

落盘（权威 holdout 目录
`~/.local/share/adaptive-kdj/data/holdout/`，不在 git 内）：

| 文件 | 根数/标签 | SHA256 |
|---|---|---|
| nvda_20261229_1m.csv（37782 B） | 390，09:31–16:00，重复0、缺口0、单调 | 8cb3ea6f4bde77f394befcf0ccdfa7f7b07361b5b9dd19f16e6ce0f0bb97ba5d |
| DATA_MANIFEST.json | holdout_days_accumulated=1，written_new_days=["20261229"]，yahoo_dropped_null_bars=1，source=yahoo_chart_api_volume_zeroed_unreliable | 71c38a7cc93a952c956656be21d16d66e0c8e1bb64e1c6da6f32ed787ca0eca8 |

DATA_MANIFEST 的 files[0].sha256 与落盘文件实测 SHA256 一致；
run_history 末条 2026-12-30T05:55:52Z written=["20261229"]
accumulated=1（共 30 条）。

## 完整性证据（积累后重跑）

命令：`.venv/bin/python -m validation.holdout_integrity
--fetch-times --out validation/HOLDOUT_INTEGRITY_EVIDENCE_20261230.json`
（只取日期戳+分钟标签，不读 OHLC 统计；
generated_utc=2026-12-30T05:55:58Z，yahoo_dropped_null_bars=1）。
结果：complete_days_counted=1，counted_days=["20261229"]，
status="1/13"。

| 日期 | 星期 | 类型 | 期望根数 | 磁盘文件/标签 | 计入 | 原因 |
|---|---|---|---|---|---|---|
| 20261228 | Mon | 普通日（cutoff） | 390 | 无（fetch 390，09:31–16:00 连续，缺口0/重复0） | 否 | cutoff_or_before_excluded |
| 20261229 | Tue | 普通日 | 390 | 有，390，09:31–16:00 连续，缺口0/重复0，SHA256 同上 | 是 | — |
| 20261230 | Wed | 普通日（当前 ET 日） | 390 | 无，未结束不取 | 否 | current_or_future_et_day_not_ended |

日历口径（单一数据源 validation/fetch_holdout.py，2026-2027）：
普通日 390 根（09:31–16:00 ET）；提前收盘日仅
20261127/20261224（cutoff 前）与 20271126，210/211 根
（09:31–13:00/13:01）；假日/周末/超日历（>2027）永不计入。
cutoff 后至今无提前收盘日、无假日、无缺失交易日。

## 历史披露

第25轮（HEAD 4c942c7）为只读 fetch 边界：20261229 fetch 形状
完整 390/390 但未落盘，计数 0/13，并披露「下一次积累应落盘
20261229，届时 1/13」。本次即该积累写入，已按披露落盘，
计数由 0/13 变为 1/13；此前 0/13 是「未积累」不是「数据
缺失」。

## 完整性口径与冻结 manifest

complete_counted 为仅标签完整性（不验 OHLC/time_key/退化），
可高估 evaluator 可评估日；holdout_evaluator.complete_days
为门权威（fail-safe）。fetch/integrity/evaluator/sigpurify
计数四面已统一日期-形状校验（第25轮）。

冻结 manifest 未变化：frozen_manifest_sha256()=
916af22fe61c16c8ce8a7e1684fead5736c3f7760488c2544de5bb10864decde
= EXPECTED_MANIFEST_SHA256，drift={}（47 文件）。本次只运行
积累路径与证据重跑，未改任何代码/冻结文件；三脏文件未碰。
