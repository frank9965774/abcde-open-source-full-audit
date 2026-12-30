# 第32轮独立审计报告（2026-12-30，北京时间）

审计对象：开发提交 abc6f76（ENG round32），基线 a58d17b
（第31轮独立审计 PASS，779 tests，manifest 2cd1cd63）。
审计员只审计不改被审计代码；三脏文件
（NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、
docs/label_replacement_record.md）未碰未提交。
隔离：不连券商、不下单、不付费；diff 25 文件扫描无
V2/四版本/formal executor/supervisor/systemd 接线（仅
文档声明与 manifest 清单行）、无 token/密钥、无占位/假
实现。NOT DEPLOYABLE。

## 结论：PASS（第32轮范围）

无 P0/P1/P2。第31轮审计新 P3（exclusive/lock 无写后
entry 校验）CLOSED；atomic/no_replace 发布后校验一并
成立。残余 P3 为已披露类（见下），定级恰当，不清零
宣称。Regime 引擎、AI 独立标注、开发数据研究三项声称
经独立复算成立；研究为负结果，不证明盈利。

## 1. 文件安全 P3 修复（自写探针，修复前/后对照）

探针方法：临时目录内 monkeypatch 写/发布窗口
（_write_all、os.replace、os.link、_open_existing_or_create
返回前）植入同 UID 换名 ABA（原 entry 改名移走、foreign
文件占位），比对 foreign/victim 字节。

修复前 worktree@a58d17b 复现（4/4 静默成功）：
- exclusive：写期间换名 -> 静默成功，目标名下是 foreign。
- atomic：replace 后换名 -> 静默成功，目标名指向 foreign。
- no_replace：link 后换名 -> 返回 True，目标名是 foreign。
- lock open：open 后换名 -> 静默返回孤儿 inode 的 fd
  （双持锁风险）；verify_open_file_entry 不存在。

修复后 @abc6f76 同探针（4/4 结构化拒绝）：
- exclusive/atomic/no_replace/lock-open 换名均抛
  ValueError，foreign 字节不变、不被覆盖。
- verify_open_file_entry：正常通过，换名后拒绝；
  SingleInstanceLock.heartbeat 接入实测（Layout 构造，
  acquire 后心跳正常，换名后下一次心跳 ValueError，
  foreign 不变）。
- 植入面 12 项：exclusive/lock 的 symlink/hardlink/FIFO
  均 ValueError 拒绝；no_replace 三植入返回 False 不覆写；
  atomic 三植入 replace 目录项本身、victim 字节不变
  （设计语义，非跟随）。victim 全程字节不变、无挂死。
- 正常路径 5 项不回归：exclusive 新建/已存在拒绝、
  atomic 覆写、no_replace True/False、lock 重开读回。

残余 P3（披露类，开发报告如实，未发现夸大）：
1. entry 校验是事后检测非预防：最终校验之后换名仍可能
   （同 UID 可 rename 目录项前提不变）。
2. lock 持锁期间换名只能在下一次 heartbeat 检出，
   两次心跳之间双持锁窗口存在（窗口=心跳间隔）。
3. 父路径 pin 时跟随一次、umask 读取窗口、ctime 同
   tick、replace 无目录 fsync——历轮披露残余不变。
4. 真实环境时序 NOT VERIFIED。

## 2. Regime Recognition Engine（regime/recognition.py）

自写探针 29 项全如预期（与第3节合计）：
- 六类合成窗口各归其类：UPTREND/DOWNTREND/RANGE/
  RALLY_FADE/DIP_REBOUND，弱漂移 -> UNKNOWN 保护。
- 因果性：只用最后 30 根（前缀加 10 根异价不改变
  结果与特征）；无未来函数，参数全在 RecognitionConfig
  披露（confirm3/reversal5/dwell5/grace3、score>=0.45、
  margin>=0.08 等），无执行/交易接线。
- 流式精确验证：进入 confirm 恰 3 根、趋势反转恰
  5 根、弱证据 grace 恰 3 根后回落 UNKNOWN、切换后
  dwell 恰 5 根才放行下一切换、坏数据立即 UNKNOWN。
- 畸形输入 9 种（空/短/NaN/None/bool/OHLC 倒挂/零/
  负/inf）全结构化 UNKNOWN 置信度 0，不抛异常；
  generator 输入可用；分数/置信度均在 [0,1]。

## 3. AI 独立标注 100（experiments/round32_regime/）

- 分布实测 UPTREND 9 / DOWNTREND 8 / RANGE 21 /
  RALLY_FADE 21 / DIP_REBOUND 14 / UNKNOWN 27 = 100，
  CSV 100 行；独立重跑 ai_label_pack()（仅每样本自身
  30 根）与保存 labels 逐条相等。
- 原包 validation/p8_label_pack.json SHA256
  789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9
  未改，human_label 0/100，AI 产物 HUMAN_LABEL 恒 null；
  P8 仍 BLOCKED_HUMAN 0/100，AI_LABEL 非人工真值、
  未同批 train-validate（报告明示）。
- ChatGPT 盲标 5 批各 20 条（UID+30 根 OHLC+六类定义），
  无 AI_LABEL 泄漏、无日期字符串；index 映射保留；
  未声称已获 ChatGPT 结果。

## 4. 开发数据研究复算（负结果成立）

独立重跑 load_dev_days()+research()（不写文件）：
20 天（19 天 390 根 + 1 天 210 根）、603 个 KDJ9 金叉
信号与保存 signals.json 逐条相等，by_regime/流式分布/
转换/成本与保存结果全等。成本往返 0.0454%（手续费
0.0054% + 假设滑点 0.02%/边，滑点双池 n=0 假设非实测），
603 信号逐笔 net = gross - 成本无一例外。
30 格中 24 格净期望为负（含 DOWNTREND TP0.4/SL0.3
未舍入 -0.000023%/笔，显示 -0.000）；6 正格全为宽 TP
（0.3-0.6%）样本内网格选择。信号未去重/无持仓约束、
OOS/PAPER_DEMO 未验证——不证明自适应应对有效，
禁投入交易，开发报告结论口径诚实。

## 5. manifest 与全量回归

- manifest 独立重算：build_manifest() 与
  validation/FROZEN_SHA256.json 深度相等，48 文件，
  SHA256
  0d0e9eff435a5641c1aeab9d5e89389aa023f6fefbb1595a218e815f58aaf555，
  drift={}，freeze_round round32_regime_safe_io_entry_checks；
  registry（experiments/REGISTRY.md）、matrix
  （docs/L1_L12_ACCEPTANCE_MATRIX.md）、evaluator
  EXPECTED_MANIFEST_SHA256 三处同步同值。
- 全量独立复跑：隔离 worktree@abc6f76，
  `.venv/bin/python -m pytest tests validation -q`
  （历轮口径 tests+validation；body 写 tests -q，
  此处注明口径）789 passed in 1250.36s，exit 0
  （开发自报 789/680.95s 单独报告；本机并发负载下
  耗时较长，无失败）。基线 779 + 新增 10 一致。

## 6. 状态项（只读核对，未看表现）

- holdout 1/13：权威目录
  ~/.local/share/adaptive-kdj/data/holdout/ 仅
  nvda_20261229_1m.csv（390 根，SHA256 8cb3ea6f…与
  进度报告一致），DATA_MANIFEST accumulated=1、
  today_et=20261230、written_new_days=[]（本轮主
  Agent 积累实跑，20261230 当前 ET 日未结束未落盘，
  cutoff 20261228 排除），NOT_EVALUATED_ACCUMULATION_ONLY；
  本审计未看 holdout 表现、未调参、未重跑 fetch。
- 滑点 REAL/PAPER_DEMO 双池 n=0 INSUFFICIENT_DATA，
  研究滑点为假设值非实测。
- P8 BLOCKED_HUMAN 0/100；真实环境五项 NOT VERIFIED。
- NOT DEPLOYABLE；Regime 引擎未经样本外验证，
  不可当交易过滤器；AI_LABEL 不可当人工真值。

## 探针计数

文件安全：修复前 ABA 4 + 植入 12 + 正常 5；修复后
ABA 4 + verify/heartbeat 6 + 植入 12 + 正常 5。
Regime/AI/研究：29 项 + 流式时序 4 序列 + 全量复算
（AI 100 条、研究 603 信号逐条比对）。
