# SIGPURIFY 协议冻结 / Holdout 积累 / 工程审计分项报告

日期：2026-12-29 17:06 CST（Asia/Shanghai）轮次
结论：**NOT DEPLOYABLE。协议冻结未被静默修改；Holdout 0/13 日
NOT_READY，未查看表现、未选参；P8 100 样本待人工标注
BLOCKED_HUMAN。隔离完整，未接 V2/四版本/券商，未下单未付费。**

## 1. 工程进度
- 协议 SHA256 重算 =
  `63c2c25d9173dec56dfca5072fae9dd60b125ba43b2b93f819aad872d6310a22`，
  与冻结值逐字一致；`sigpurify_p1_fixes.py` / `experiments/REGISTRY.md`
  / `signal_purification.py` 相对 HEAD e6bd637 无静默修改（本轮仅改
  holdout 完整性门与测试，未触 PROTOCOL 定义，SHA 复算不变）。
- 独立审计发现的 holdout 门弱点已在首个完整 holdout 日产生前整改：
  完整日改为精确连续分钟标签（09:31..16:00 共 390 / 09:31..13:00
  共 210 / Yahoo 09:31..13:01 共 211），缺根、重复、乱序、
  210 根 ending 13:01 的伪完整日一律拒绝；`holdout_status()` 同步
  校验连续分钟 + ET 日期 < 今日，手放伪完整文件不计数；manifest
  计数只统计完整 holdout 文件；CSV 原子写（tmp+replace）；
  manifest 损坏时保留为 DATA_MANIFEST.corrupt.json，不静默重置历史。
- 全量回归 `.venv/bin/python -m pytest tests validation -q`：
  **250 passed**（含新增缺根/重复/乱序门控断言）。
- 每小时流水线 `nvda-adaptive-kdj-autonomous-pipeline` 实测 enabled，
  上一轮 2026-12-29 16:48:38 CST succeeded，下一轮约 17:41:40 CST；
  每轮先跑 holdout 积累。真实 VM 替换恢复仍 NOT VERIFIED（未冒充）。

## 2. 实验进度
- E1–E20 探索性结论不变：20 日已触碰，全组 @5bp 净负，无稳定
  正净期望，否定为可交易优势；3m A 仅重点研究对象，不选参。
- 1m/3m/5m 全部实验记录保留：`signal_purification_results.json`
  三周期各 13 组齐全（baseline/A/B/C/未来条件组/E19 消融/E20
  敏感性），主组 n：1m 640/144/186/139，3m 202/41/56/33，
  5m 123/23/34/16，小样本组如实保留未删。
- 未达门槛前不评估 holdout、不调参、不提前宣布结论；达 >=13 个
  完整交易日且主组 n>=30 后按冻结协议一次性评估 E1–E20（上限
  30 日，Holm-Bonferroni 多重比较）。

## 3. Holdout 积累进度
- 本轮实测运行 `validation.fetch_holdout`（2026-12-29 17:06 CST，
  ET 04:06 美股未开盘）：today_et=20261229，written_new_days=[]，
  skipped 仅 20261228（cutoff），**holdout_days_accumulated=0**，
  evaluation_status=NOT_EVALUATED_ACCUMULATION_ONLY。
- manifest `validation/holdout/DATA_MANIFEST.json` run_history 已
  append 本轮记录（完整性、日期、SHA 字段齐全，files=[]）；
  holdout 目录无数据 CSV，无中途表现泄漏。
- 首个可积累完整日为 2026-12-29 美股收盘后（ET 日期 < 次日才
  计数）；Yahoo 约 30 自然日回补窗内自动补齐，超窗缺失如实披露。

## 4. 审计状态
- 独立只读审计（子 Agent）：**PARTIAL PASS，无 P0**。协议冻结
  PASS、P8 标注包 PASS、三周期记录 PASS；holdout 积累器与隔离
  PARTIAL（弱点见工程进度，已整改门控两项）。
- 剩余 P1：P8 人工标注 0/100（Regime 准确率 NOT VERIFIED）；
  holdout 0/13 日 NOT_READY（设计内）；holdout 评估器/主组 n 检查/
  30 日上限取样规则须在达门槛前冻结实现。
- 剩余 P2（已披露、未修、不阻断冻结协议评估）：重叠样本 CI 未
  校正、39/117 格多重性未明示格数、收盘截断未量化报告、量能
  全零不可修（18/20 日）、真实 VM 恢复 NOT VERIFIED、run_history
  截断 50 条、ALL.txt 未提交大变更、coding-agent 对外通道与
  项目外数据文件引用。密钥扫描 0 实际凭证，券商接线 0。
- P8 待人工清单已生成 `validation/P8_PENDING_HUMAN_CHECKLIST.md`
  （100 个 sample_id + anchor SHA 前 12 位，human_label 全待人工，
  未伪造未自动填充）；标注页/说明/模板齐全，等 frank 一次集中标注。

## 5. Git SHA
- 审计基线 HEAD：`e6bd6370feeb4def22148de4cf2eed44a2cdbbb4`
- 本轮提交：见提交后队列/日报记录（holdout 门整改 + P8 清单 +
  本报告 + manifest run_history）。
- 协议 SHA256：
  `63c2c25d9173dec56dfca5072fae9dd60b125ba43b2b93f819aad872d6310a22`
