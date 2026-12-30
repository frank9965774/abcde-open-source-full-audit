# Holdout 进度报告（2026-12-30 第27轮，开发方初稿）

状态：**1/13**，`NOT_EVALUATED_ACCUMULATION_ONLY`，
evaluation=NOT_READY，evaluated=False。未看策略表现、
未调参、未看 OHLC 统计、未插值、未合成。门：≥13
完整日 + 主组 n≥30 一次性评估，未达门不评估。
NOT DEPLOYABLE，不连券商、不下单。

## 第27轮核实（只读计数）

- 开发提交 0248fa1 正常积累路径实跑：today_et=20261230，
  written_new_days=[]，holdout_days_accumulated=1。
- 硬链接续作后只读计数复核：sigpurify holdout_status()
  默认路径 accumulated=1/13，唯一日
  nvda_20261229_1m.csv 390 根 complete=True（真实日
  st_nlink==1 未被新硬链接拒绝误伤）。
- 20261228 cutoff 排除，20261230 当前 ET 日未结束
  未落盘。holdout fetch 只读积累可继续，不调参。

## 计数口径（第27轮后）

四计数面统一：规范名 nvda_YYYYMMDD_1m.csv（8 位真实
日期戳）、普通文件非 symlink 且 st_nlink==1（硬链接
拒绝披露）、O_NOFOLLOW 安全单次读取且目录项与打开
inode 一致、同一 inode 不重复计数、无效 UTF-8/
csv.Error 结构化拒绝披露不计数、日期形状与
cutoff/current/holiday/weekend/early-close 规则不变。
evaluator complete_days 为闸门权威。
