# 第35轮独立审计报告（2026-12-31，北京时间）

审计对象：第34轮开发提交 c462210（基线 58ec5f2，第33轮
独立审计 PASS）。审计范围仅限第34轮声称的 P3-a..P3-f
修复与其工件/研究/冻结同步，不做新功能开发，未改任何
代码逻辑。

## 结论：PASS（仅限 round34 范围）

无 P0/P1/P2。第33轮新 P3-a..P3-f 全部 CLOSED（自写探针
证据见下）。新发现 P3 残留 3 项（披露类、fail-open 仅限
调用方契约外畸形入参、模块无执行接线，见第5节），下轮
顺手修，不构成 PARTIAL。NOT DEPLOYABLE 不变。

## 1. 基线与隔离核对

- HEAD=c462210，git status 仅三脏文件：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt (M, sha256 aa4d9b8d…)、
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md (??,
  f1e42cb0…)、docs/label_replacement_record.md (??,
  e0a81d13…)，审计全程未碰未提交（提交后复核哈希）。
- diff 58ec5f2..c462210 共 17 文件，全部在本项目内；
  密钥扫描无 token/密钥/密码（唯一命中为开发报告自述句）；
  占位扫描无 TODO/FIXME/NotImplemented（唯一 pass 为
  release 清理注释行，属真实逻辑）；隔离扫描无券商/下单/
  V2/formal/supervisor 接线（systemd 仅既有冻结文件名）；
  无未来函数新增（recognition 仍只用给定窗口）。

## 2. 自写探针（不信开发测试）

探针 51 项，同一脚本跑 post-fix（c462210）与 pre-fix
临时 worktree（58ec5f2）：

- post-fix：51/51 PASS。
- pre-fix：17/51，34 项失败复现原缺陷，包括 heartbeat
  seek/write/fsync/外部关闭 fh 后 acquired/fh 未清理且
  不可复用、release 关闭 fh 抛 "I/O operation on closed
  file"、config range_change_pct=0/efficiency_range=0
  构造被接受且绕过构造后 classify 抛 ZeroDivisionError、
  窗口中部 forming/closed（True/1/1.0/False/0/0.0）与
  重复/倒序 ts 不故障、毫秒 ts 不拒绝、无 ts 时非法 now
  被忽略、部分 ts 缺失不故障。pre-fix generator 输入被
  数据质量检查消费空、classify 报"数据不足"（post-fix
  物化一次后正常分类，reason 为待确认 RANGE）。
- pre-fix worktree 用后已清理。

逐项（post-fix）：

- P3-a：heartbeat seek/write/fsync/entry-verify/外部关闭
  fh 五种失败均抛错且清理 acquired=False、fh=None，
  对象可重新 acquire；verify 失败时换入的 foreign 文件
  字节不变（FOREIGN-BYTES 原样）；acquire 期 heartbeat
  fsync 失败同样清理可复用；release 对已关闭 fh 幂等
  不抛错、重复 release 与未 acquire 即 release 均安全，
  之后可重新 acquire；release 后 heartbeat 为 no-op。
- P3-b：range_change_pct=0/0.0、efficiency_range=0/0.0
  构造均 ValueError 拒绝（负值亦拒）；object.__setattr__
  绕过构造置 0（单项与双项）后平盘窗口 classify 不抛
  ZeroDivision（评分守卫按精确匹配计分，RANGE 分数
  1.0）；畸形入参 None/int/str/坏 OHLC 仍 UNKNOWN
  置信0；正常平盘仍 RANGE 不回归。
- P3-c：窗口任意位置（首根/中部/末根）forming=
  True/1/1.0、closed=False/0、is_closed=0.0 均 UNKNOWN
  置信0 且 reason 标明位置；窗口内任意位置重复/倒序
  ts（含首对）均故障；forming=0+closed=1 全窗口不
  故障；故障 bar 滑出窗口（31 根中第0根 forming=1）
  后恢复；对象型 bar forming=1 同样检出；干净窗口无
  数据质量故障。
- P3-d：毫秒 ts（全窗口 ×1000）明确 UNKNOWN 拒绝、
  reason 写明秒级契约不换算；毫秒 now 同样拒绝；
  generator 输入与 list 输入分类一致且无数据质量故障；
  generator 内 forming 中部 bar 仍检出；无 ts 时非法
  now（"soon"/NaN/Inf/True/毫秒值）全部 UNKNOWN 不
  忽略，无 ts+合法 now 不故障；窗口 ts 部分缺失（中部/
  首根/require_timestamps 三种）均故障；中部坏 ts
  类型故障；stale 仍故障；秒级 ts+近 now 正常。
  另探：ts=1e11 恰界拒绝、timestamp 键毫秒拒绝、
  epoch 键秒级正常、ts=True 故障、负毫秒 now 拒绝。
- P3-e：EXTRA_FROZEN_FILES 含 Claude 五工件
  （labeling_script.py、claude_labels_100.json/csv、
  cross_validation.json、cross_validation_script.py），
  五者均在 manifest55 内；独立复算 agree=61/100、
  kappa=0.5222（全精度 0.522234…）、AI 分布
  U9/D8/R21/RF21/DR14/UNK27、Claude 分布
  U13/D7/R18/RF30/DR16/UNK16、anchor 不一致 0、
  HUMAN_LABEL 非空 0/0；cross_validation_script.build()
  序列化与既有 cross_validation.json 逐字节一致，
  SHA256 24ea14a3b1186f378a564f6f186a2804fa6a451d1102
  26932f86afe724b9d01d；CSV 100 行。pre-fix 对照：
  EXTRA_FROZEN 无 Claude 工件、manifest 50 文件、
  cross_validation_script.py 不存在，缺陷属实。
- P3-f：独立由 signals.json 逐信号 *_unrounded 复算
  30 格期望均值，与结果文件 net_expectancy_pct_
  unrounded 逐格一致（容差 1e-12，0 不一致）；24/30
  格未舍入净负、6 格正（样本内宽 TP）、0 格零；
  DOWNTREND 最佳格 TP0.4/SL0.3 显示 -2.1e-05、
  未舍入 -2.0921956486357398e-05（约 -0.000021%），
  candidate=null；结果文本中数值型 -0.0 token 为 0
  （仅 rounding_note 说明文字含 "-0.0" 字样）；pre-fix
  结果 DOWNTREND best_in_sample_net_pct=-0.0 且格内
  net_expectancy_pct=-0.0，缺陷属实；逐信号 3015 个
  outcome net=gross-cost（cost_rt 0.0454%）全对；
  信号 603、截断窗标记复数 53/603 与字段一致；
  registry/matrix 均含第34轮条目、Claude 一致 61/100
  与 kappa 0.5222、manifest 新 SHA，旧 725fda49 仅作
  历史/取代说明残留，无现行口径冲突。

## 3. Manifest 独立重算

build_manifest() 重建（不写文件）：55 文件，
freeze_round=round34_p3a_f_lock_config_streaming_labels，
重算 SHA256=
86aa6b551ba452d6caf714b0c776252f65b974950f3807f089ec2a839c9cb659，
与 EXPECTED_MANIFEST_SHA256 常量、FROZEN_SHA256.json
文件哈希、registry/matrix 记录四方一致；重建文本与
冻结文件逐字节相等；_drift()={}。

## 4. 全量回归（独立复跑）

隔离 worktree @c462210，用主目录 .venv 解释器：
`.venv/bin/python -m pytest tests validation -q`
→ 850 passed in 670.13s，exit 0（wall 11m11s）。
与开发自报 850/669.08s 分开计，不混报。无失败，
无环境问题需归因。

## 5. 新发现残留（P3，下轮修）

均为调用方契约外畸形入参、模块无执行接线，不泄漏、
不推进任何门，定级 P3 披露类：

1. closed="false"（字符串）为真值不故障；forming=
   "false" 反而故障（fail-closed 方向）。字符串型
   标志未规范化，契约只声明真假值 1/0。
2. closed=1 与 is_closed=0 冲突时取先出现键（closed）
   不故障；冲突标志未做一致性检查（closed=None+
   is_closed=0 则正确故障）。
3. 负数秒级 ts（如 -1700000000 起递增）被接受不
   故障；ts 下界未校验（上界毫秒守卫有）。

## 6. 诚实状态（不变，未偷看未编造）

holdout 1/13 未看表现、fetch 未跑、禁 holdout 调参；
滑点 REAL/PAPER_DEMO n=0 INSUFFICIENT_DATA（研究
滑点为假设值，cost 0.0454% 口径已复核）；P8
BLOCKED_HUMAN 0/100，AI/Claude 标签均非人工真值，
过程级盲性 NOT VERIFIED，ChatGPT 盲标未回、待 frank
转发，未编造；真实环境五项 NOT VERIFIED；十二层
PASS 6 / PARTIAL 6 / FAIL 0；研究负结论未改，单日/
样本内正格不证明盈利；NOT DEPLOYABLE。

## 7. 上传

报告上传 GitHub frank9965774/abcde-open-source-full-audit，
Raw URL 与 HTTP 码见队列 round35 条目（上传后回填）。
注：custom.github/bin/upload.py 为硬编码 ABCDE zip
脚本（无 --help，执行即跑其固定流程；审计中误以
--help 调用后已立即终止、无输出，未确认其产生任何
变更），故改用同一 surrogate 凭证机制的通用 Contents
PUT 上传本报告，未把 token 写进任何文件/日志。
