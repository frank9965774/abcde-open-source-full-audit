# SIGPURIFY-20261229 审计 P1 修复 + 协议冻结报告

日期：2026-12-29（Asia/Shanghai）
结论：**NOT DEPLOYABLE。P1 五项已修复并冻结协议；探索集全组 @5bp 净负，
无稳定正净期望，如实否定为可交易优势；3m A 仅保留为重点研究对象，
不选参、不宣布通过。Holdout 0 日积累，NOT_READY。**

## P1 逐项修复
1. 未来条件披露：A_same_batch_as_C 与 A_not_confirmed_within30
   成员资格在 30 根确认窗后才知道，立即入场净值不可实现。代码
   FUTURE_CONDITIONED_GROUPS + 每组 future_conditioned/
   tradable_at_entry 标志 + JSON WARNING 已入
   signal_purification.py/results.json（重跑数字逐项不变，仅新增
   披露字段与 note）。
2. 结论口径纠正：a4fcaf3 提交信息「except small-n cells」不准确。
   @2bp 精确正格 4 个：3m A_same_batch_as_C n=33 +0.0139%
   （未来条件）、3m E19_A_plus_Klt50 n=33 +0.0018%、3m
   E20_A_hist_run3 n=15 +0.0333%、5m A_not_confirmed n=7 +0.0295%
   （未来条件）。全部 @5bp/@10bp 转负。主组 baseline/A/B/C
   @2bp 全负成立。历史不改写，REGISTRY amendment 为纠正记录。
3. 协议冻结：experiments/REGISTRY.md amendment + 代码 PROTOCOL
   canonical JSON，SHA256
   63c2c25d9173dec56dfca5072fae9dd60b125ba43b2b93f819aad872d6310a22。
   冻结内容：KDJ 部分窗预热/init50/j>=8、MACD 日重置种子、
   entry/barrier（NEITHER/AMBIGUOUS 计 0）、成本（费 4.20 美元
   @18k + 滑点 2/5/10bp/边，主 2bp、稳健门 5bp）、数据口径
   （Yahoo 1m 量能置零披露）、多重比较（E1-E20 一族、Wilson95、
   p 值 Holm-Bonferroni、重叠非独立、n<30 标记）、holdout
   一次性评估规则与成功门槛。变更即新家族新 holdout。
4. Warmup 敏感性 j>=35（信号 bucket）：1m A n=127 net@2bp
   -0.0523（全量 -0.0536）；3m A n=31 -0.0295（全量 -0.0109，
   更差，warmup 不解释 3m 相对优势）；5m A n=11 +0.0139
   （全量 n=23 -0.0351，小样本翻正，@5bp -0.0461 仍负）。
   5m A+K<50 warm n=9 +0.0422/@5bp -0.0178。j>=35 敏感性已
   冻结为 holdout 评估强制伴随项。注意 j>=35 与日内时段混杂
   （5m 即开盘 175 分钟后），探索集无法分离 warmup 效应与
   时段效应。
5. 预注册时点：git 仅证明注册表 334333d 先于结果 a4fcaf3
   94 秒，计算时点不可由 git 验证；探索性预注册声称降级。
   Holdout 预注册成立（注册时 holdout 数据不存在）。

## K<50 与 MACD 早期动能组合（重复计分检查）
A 定义不含 K 值，无字面重复计分；但两者同为下跌动能衰减代理，
经验重叠高：P(K<50|A)=1m 0.826/3m 0.805/5m 0.870，
Jaccard 0.29/0.24/0.25。
net@2bp/@5bp（探索集）：
- 1m：A&K<50 n=119 -0.0381/-0.0981；A&K>=50 n=25 -0.1273；
  nonA&K<50 n=265 -0.0348（优于 A&K<50）；K<50 单独 n=384
  -0.0359 优于 A 单独 -0.0536。1m MACD 早期条件无增量。
- 3m：A&K<50 n=33 +0.0018/-0.0582；A&K>=50 n=8 -0.0633；
  nonA&K<50 n=94 -0.0415；K<50 单独 -0.0303，A 单独 -0.0109；
  组合微正仅 @2bp，@5bp 负。
- 5m：A&K<50 n=20 -0.0333/-0.0933；nonA&K<50 n=56 -0.0848；
  K<50 单独 -0.0712，A 单独 -0.0351。
判定：K<50 是主要区分项，MACD 早期增量仅 3m/5m 探索性、
1m 为负，三周期不一致；全组 @5bp 负。不选组合、不调阈值。

## 三周期保留与 5bp 否定
1m/3m/5m 全报告。探索集全部组（主组+消融+敏感性+未来条件组）
@5bp 净期望为负（机器枚举 all_5bp_negative=true）。按预注册
稳健门如实否定：当前无稳定正净期望，不强行优化历史数据；
仅 untouched holdout 按冻结协议可推翻。

## Holdout 积累
validation/fetch_holdout.py：仅完整日（390 根/16:00 ET 或
210 根/13:00 ET、ET 日期<今日、>2026-12-28），不覆盖、
manifest+SHA、只积累不评估。2026-12-29 17:00 CST 实测：
today_et=20261229，美股未开盘，写入 0 日，积累 0 日，
NOT_READY。达到 >=13 日且主组 n>=30 后一次性评估 E1-E20，
上限 30 日，禁中途查看/调参。每小时流水线自动积累。

## 工程证据
- 新增 validation/sigpurify_p1_fixes.py、fetch_holdout.py、
  test_sigpurify_p1_fixes.py（6 测试）；披露补丁入
  signal_purification.py。
- 全量回归 250 passed（tests+validation）。
- 结果 validation/sigpurify_p1_fixes_results.json；
  holdout manifest validation/holdout/DATA_MANIFEST.json。
- 隔离：不接 V2/四版本/券商/真实账户，无下单无付费；
  P8 100 样本 human_label 全空 BLOCKED_HUMAN。
- 独立审计（子 Agent 只读复核）：PARTIAL PASS 无 P0，五项
  ①②④⑤真修复数字全复现，③冻结部分修复。审计 P1 两项已同日
  整改：primary groups/PF/滚动窗/E18/E20 判据补入 PROTOCOL
  （SHA 更新为 63c2c25d…）、holdout 改 period 回补窗+早收盘
  211根/13:01 形态+run history+完整性复核、队列 K<50 摘要
  纠正、warmup 与日内时段混杂披露。本报告与全部文件在首个
  holdout 日产生前 git 提交锚定。
