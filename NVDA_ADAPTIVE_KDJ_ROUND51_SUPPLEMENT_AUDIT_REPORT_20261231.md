# Round51 补缺独立审计报告（2026-12-31）

结论：**PASS（仅补缺范围）**。无 P0/P1/P2；新 P3×2 披露（见 §5）。
本审计只读被审代码，未改代码、未 git commit、未上传、未改状态/队列/日报；
仅写本报告。隔离同历轮：未碰 V2/券商/订单/网络，holdout 只计数不读不评估，
四脏文件未碰（SHA 复核未变，见 §4）。

背景：预注册 7e30f5e，开发 1cbb417，独立审计 9d808f4 PASS；本报告审其后
未提交补缺（`git diff HEAD`，排除四脏文件）：11 文件、+1189/-46 行，其中
代码 `corecap/round51.py` +179、`corecap/round50_core.py` 6 行、
`tests/test_round50_oos.py` +102、`tests/test_round51.py` +27，
两份 results.json 与报告/状态/队列/日报同步。

## 1. diff 逐项核对（对预注册 experiments/round51/PREREGISTRATION.md）

- 逐宇宙标签延迟：新增 `delayed_label_sensitivity_universe` /
  `universe_label_delay`，每宇宙每切分报年龄分布/分档与
  delay 0/1/3/5 敏感性，符合预注册 §3「每宇宙每切分」。
  因果性：过滤只用 `stream[idx-delay]`（delay>=0，idx-delay>=0 守卫），
  无未来标签；RF_trade 保持交易级过滤、RF_signal/RF_low 信号级
  （RF_low 另保留 sep<=5.5799 且 dev_sma20_pct<=0，阈值未改）。
- 特征符号一致性去 n>=5 门槛：`sign_agree` 改为任意非零 n、非零期望
  即报，另报 `sign_agree_n_ge_5` 变体。预注册 §3 只写「符号一致性」，
  无 n 门槛，原 n>=5 属额外设定，去除与预注册一致；判定/阈值未改。
- 导入闭包纳入外部/标准库顶层导入：`_imports_of` 改为递归收集
  模块级 if/try/类体内的顶层导入，`import_closure` 新增
  `all_top_level_import_names_in_closure_files`，banned 检查覆盖
  闭包文件全部顶层导入名（不再只查项目模块），符合预注册 §2 P3-e。
- 滞回参数实读：`_hysteresis_params()` 运行时读
  `RecognitionConfig` 默认值，替代原字面量；值不变
  （confirm=3、reversal_confirm_bars=5、min_dwell=5、
  unknown_grace=3、window=30）。
- LOCO 旧值全表：`ROUND50_LOCO_OLD_SUPERSEDED` 补全 2 切分×4 分量，
  组件求和改固定顺序 `S2_COMPONENT_ORDER`（round50_core 同步），
  消除 dict 顺序依赖；方法仍为直接求和舍入 9 位（P3-a）。
- 段首显式字段：round50_core 结果新增 `segments_start_ge29`
  （=原 `segments`），纯字段补充，计数不变（P3-b）。
- OOS 攻击测试补 5 项：`test_more_bar_attacks_refused`（9 类 bar 变异）、
  `test_real_mode_cutoff_and_invalid_calendar_refused`、
  `test_only_first_13_complete_content_validated`、
  `test_incomplete_days_skipped_for_first_13`、
  `test_verdict_pf_null_and_raw_fields`，均在预注册 §1 攻击清单内，
  只加测试、未改 `corecap/round50_oos.py`。
- 附带：daily_distribution 新增盈利日占比双分母与全日分位数、
  pooled 新增时段分布，均为描述性补充。
- 未发现改阈值/假设/判定、占位/假实现、未来函数、隔离破坏；
  diff 新增行密钥扫描（token/secret/password/api-key/longbridge/
  broker/socket/urllib/requests）无命中。

## 2. 自写探针（/tmp/probe51.py，不入仓）：73/73 PASS，退出码 0

- 符号一致性 4 项：n=1 双正 sign_agree=True 且 n>=5 变体 None；
  n=1 异号 False；n=6 双正两者 True；零期望 None。
- 滞回实读 1 项：reversal_confirm_bars=5 且与 RecognitionConfig
  字段逐一相等。
- 导入闭包 3 项：临时假根目录构造 entry（含顶层 `import socket`、
  `from urllib import request`、if 块内 `import subprocess`、
  类体内 `import requests`、经 helper 传递 `import longbridge`、
  函数内懒导入 broker_xyz），banned 抓到
  [longbridge, requests, socket, subprocess, urllib, urllib.request]，
  懒导入未误报；真实闭包 banned=[]、顶层导入名 36 个无 socket。
- LOCO 9 项：旧值全表 8 值与旧 results.json（c604418 版，
  SHA dd34bc83）逐一相等；新 without-sep 训练 -0.0702 /
  验证 -0.0921 与 results51 一致。
- 段首 2 项：results51 segment_counts 训练 96=87+9、
  验证 26=25+1；round50_core `segments_start_ge29`=87/25 显式存在。
- 逐宇宙标签延迟 37 项：3 宇宙×2 切分 delay0 n 与期望复现宇宙本身
  （年龄分档 n 合计=交易数），24 个 delay 格 n/mean/net 与
  results.json 逐一相等；手工独立复算 RF_low 验证 delay3
  n=16、net=338.70 与结果一致。
- OOS 新增攻击 17 项：9 类 bar 变异（09:29 盘外、非分钟对齐、
  时间戳倒序、bool 时间戳、负/NaN volume、open=0、close<0、
  high=inf）全 REFUSED 且计算计数=0、无 claim 残留；
  真实模式坏日期 20261228/20261242/99999900 全 REFUSED、计算=0、
  真实 CLAIM/results 未创建；仅前 13 完整日内容校验、
  不完整日跳过+claim 载荷、PF null 判定均通过。
  （探针首跑 71/73，2 项失败为探针计数包装漏 `synthetic` 参数的
  自身 bug，修正后 73/73；非被审代码问题，如实披露。）

## 3. 复跑与比对

- 定向测试：`.venv/bin/python -m pytest tests/test_round51.py
  tests/test_round50_oos.py tests/test_round50_core.py -q`
  → **52 passed, 1 failed，退出码 1**（11.74s）。
  唯一失败 `test_holdout_refused_and_h1h4_not_evaluated`：
  断言 `experiments/round51_oos` 不存在。审计开始时该目录确实
  不存在（已实测），审计进行中被并发进程创建
  （2026-12-31 12:24 UTC 出现 `evaluator.py`，疑似下一轮开发，
  非补缺内容、非本审计创建；补缺 11 文件 diff 在此期间未变）。
  故该失败不归因于补缺，但定向套件在审计结束时非全绿，如实记录。
  开发方称定向 76 passed 含另两文件（test_round49_l5l6l4 +
  test_round48_corecap），本审计 3 文件共 53 项（14+25+14）与之吻合。
- 重跑：`.venv/bin/python -m corecap.round51 /tmp/r51_rerun.json`
  退出码 0，与 `experiments/round51/results.json` 逐字节一致
  （cmp 无差异），SHA256 a4180b01f16301446c3d38dcffb942bb2c
  79fe5664cc97974e09f25764895b0f，与开发方所称一致。
  results50 SHA d107a94f56bd22bf134b4964ea701bf16e722a9b4a84
  33ff5019392d9c4d061a 与所称一致（本审计未重跑 round50_core）。
- 真实 `experiments/round50_oos/CLAIM.json` 与 `results.json`
  不存在（目录仅 PREREGISTRATION.md）；`experiments/round51_oos`
  审计开始时不存在、审计中被并发创建（见上）。
- manifest55 只读复算（`validation.freeze_manifest.build_manifest`
  与 `validation/FROZEN_SHA256.json` 比对）：55 文件 drift={}，
  SHA f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c。
- 四脏 SHA 未变：ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
  BOOTSTRAP_EVIDENCE f1e42cb0…、label_replacement_record e0a81d13…。
- **全量 1159 passed（930.93s）为开发方所跑，本审计未独立复跑全量。**

## 4. 关键数字确认（探索性，验证集复用）

- RF_trade / RF_signal：训练 98 笔、期望 +2.39 美元/笔；
  验证 29 笔、+3.63。两宇宙逐宇宙标签延迟同值
  （训练 delay0/1/3/5 期望 +2.39/-0.48/-2.45/-0.88，
  验证 +3.63/+3.63/+8.38/-2.78），延迟 1 根训练即翻负。
- RF_low：训练 63 笔 +4.31，验证 20 笔 +14.82；
  延迟期望训练 +4.31/+0.82/-1.14/+4.74（n 63/63/56/47），
  验证 +14.82/+14.81/+21.17/+10.64（n 20/20/16/14），小样本波动大。
- LOCO without-sep Spearman 训练 -0.0702 / 验证 -0.0921 确认；
  旧值 -0.0716/-0.1069 作废，旧全表其余 6 值与新值相同。
- 段首训练 96=87+9、验证 26=25+1，`segments_start_ge29`=87/25 确认。

## 5. P3 披露（无 P0/P1/P2）

- P3-1 导入闭包相对导入盲区：`from . import socket`（module 为
  None）不被 `_imports_of` 收集，`from ..broker import x` 被记为
  `broker.x`（level 被忽略）。当前闭包文件无相对导入、无实际
  漏报，但检查器对相对导入形式的 banned 模块不完备。
- P3-2 定向套件时效性：`test_holdout_refused_and_h1h4_not_evaluated`
  以「round51_oos 不存在」为断言，下一轮合法创建该目录后必然
  转红（审计中已实际发生，见 §3）；提交补缺时主协调需知悉
  该测试随后需更新，且全量 1159 的绿状态以开发方运行时刻为准。

## 6. 诚实标注

全部旧 20 天结果为探索性（hypothesis-generating），验证集已被
Round48/49/50/51 复用，不构成 OOS 通过、不证明盈利；
holdout 2/13 只计数、未读未评估，真实 13/13 未运行；
真实滑点 n=0，P8 人工标签 0/100，真实环境 NOT VERIFIED，
**NOT DEPLOYABLE**。补缺未改变任何阈值、假设与判定，
H1–H4 仍冻结未评估。
