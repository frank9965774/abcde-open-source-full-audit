# Holdout 进度报告（2026-12-30 第28轮，开发方初稿）

状态：**1/13**，`NOT_EVALUATED_ACCUMULATION_ONLY`，
evaluation=NOT_READY，evaluated=False。未看策略表现、
未调参、未看 OHLC 统计、未插值、未合成。门：≥13
完整日 + 主组 n≥30 一次性评估，未达门不评估。
NOT DEPLOYABLE，不连券商、不下单。

## 第28轮核实（正常积累路径，只落盘计数）

- `.venv/bin/python -m validation.fetch_holdout` 实跑
  exit 0：today_et=20261230，written_new_days=[]，
  holdout_days_accumulated=1。
- 20261228 cutoff 跳过，20261229 已积累不覆盖，
  20261230 当前 ET 日未结束未落盘。
- 本轮 guard 内容哈希改安全单次读取（FIFO/symlink/
  硬链接日名结构化拒绝），真实日单链接未受影响，
  计数仍 1/13。holdout fetch 只读积累可继续，不调参。

## 计数口径（第28轮后）

四计数面统一：规范名 nvda_YYYYMMDD_1m.csv（8 位真实
日期戳）、普通文件非 symlink 且 st_nlink==1（硬链接
拒绝披露）、O_NOFOLLOW 安全单次读取且目录项与打开
inode 一致、同一 inode 不重复计数、无效 UTF-8/
BOM/NUL/超大字段结构化拒绝。guard 内容哈希面同等
安全读取（BOM 日仍入哈希集，严于计数面）。
