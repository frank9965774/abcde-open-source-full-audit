# 第45轮审计交叉复核 + P3-a 关闭报告（2026-12-31，北京时间）

审计对象：开发 commit f593bc3（基线 f5954fa；第44轮开发
3a3dd17、独立审计 923ad71 PASS 本轮范围、980 passed、
manifest55 f77b7b1c、holdout 1/13）。审计开始时主树 HEAD=
f593bc3，分支 autonomous-12layer-20261229；审计期间并发
流水线已提交第45轮独立审计 ae25903 PASS（探针 69 项
50/69→69/69、隔离全量 1024 passed 805.78s exit0、
manifest55 f77b7b1c drift={}、新增 P3x2）及队列回填
9c58281，本报告不覆盖其
NVDA_ADAPTIVE_KDJ_ROUND45_AUDIT_REPORT_20261231.md，
定位为独立交叉复核 + 第44轮 P3-a 关闭，仓内用不冲突
命名 NVDA_ADAPTIVE_KDJ_ROUND45_AUDIT_CROSSCHECK_P3A_REPORT_20261231.md
（任务指定路径 ~/workspace/NVDA_ADAPTIVE_KDJ_ROUND45_AUDIT_REPORT_20261231.md
为同一内容副本）。并发 worktree /tmp/wt45_* 未触碰。开发与审计隔离：
自写探针在两隔离 worktree（pre f5954fa / post f593bc3）
同一探针复跑；全量在隔离 worktree 复跑（见下）。
不接入/修改 V2、四版本、formal executor、supervisor、
systemd、正式 DB；不连券商、不下单、不付费、不调冻结
策略参数；不看不 fetch holdout（只沿用 1/13 计数）。
四脏文件原状未碰、未提交，sha256 开始/结束一致：
NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…、
NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
922257c4…、NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
f1e42cb0…、docs/label_replacement_record.md e0a81d13…。

## 结论

- 研发（Round45 dev f593bc3）：PASS（本轮范围）——
  第44轮交叉审计 P3（自定义 BaseException 未结构化）
  已修复，探针与全量独立复现（见下）。
- 独立审计交叉复核：PASS（第45轮范围，与 ae25903 一致）。无 P0/P1/P2。
- 第44轮审计 P3-a（int 键/>4096 键披露 over-flag 规则
  未明确）：Round45 dev 未处理（开发报告明文列为残余）；
  本审计已处理关闭——行为本已 fail-closed 正确，缺的
  只是明文规则与回归锁定，现已补 docstring/注释规则 +
  15 项回归测试，逻辑零改动（diff 仅注释）。
- 无新增 P0-P3；ae25903 新增 P3x2 与既有残余见下。
- NOT DEPLOYABLE 不变；不证明策略盈利，不解除闸门。
  代码安全本轮 PASS；策略负结果不变；真实环境五项
  NOT VERIFIED；部署 NOT DEPLOYABLE。

## P3-a 明确规则（本审计定版）

fetched 契约 = {真实 str 日期戳: [time_et, ...]}，真实
str 子类键接受。任一非真实 str 键（int 含 bool、bytes、
None、float、__class__ 伪装 str）→ 整份 fetched 披露
malformed：fetched_malformed=True、所有行无 fetched
披露（连自身键合法的行也不披露）、计数与 fetched=None
完全一致。int 键明确不兼容：不强制转戳（会掩盖调用方
契约 bug）、不静默忽略（会 under-disclose）；仓内唯一
调用方 fetch_times_only→main 产真实 str 戳键，无 int 键
调用方证据。键扫描上限 4096：恰好 4096 个真实 str 键
接受，第 4097 个键（即使全真实 str）同样整份 malformed、
计数不变；合法 per-day fetched 小几个数量级，上限同时
约束敌意迭代工作量。两者均披露级、不能计数/推进门。

证据：自写探针 int/bool/bytes/None 键、混合 int+合法键、
恰好 4096、4097、str 子类键、完整日计数不变等项在
pre f5954fa 与 post f593bc3 均已通过（行为先于规则）；
新增 tests/test_round45_p3a_fetched_disclosure.py 15 项
锁定（零行/有行 × int/bool/bytes/None/float、混合键、
4096/4097 边界、str 子类、完整日计数）。

## 自写探针（36 项，两隔离 worktree 同一探针）

修复前 @f5954fa **27/36**、修复后 @f593bc3 **36/36**。
修复前 9 项失败与开发声称一致：自定义 BaseException 在
入口 get/迭代/键 eq（零行+有行 6 处）、逐行 get/eq
（2 处）、纯自定义 BaseExceptionGroup（1 处）向上传播
未结构化。修复后全部结构化 fetched_malformed 且整表
（rows/计数/counted_days）与 fetched=None 一致；
KeyboardInterrupt/SystemExit/GeneratorExit 及 KI 子类、
含三件套的（嵌套）BaseExceptionGroup 在入口与逐行均
原样传播不吞；ExceptionGroup(RuntimeError) 结构化；
正常 fetched 披露保留、None/空不误标、完整日计数在
敌意/int 键 fetched 下不变。开发探针 33/42→42/42 与
本审计独立探针方向一致（矩阵不同，不复用开发探针）。

## 全量回归（独立重跑，隔离 worktree）

隔离 worktree @f593bc3 + 本审计 P3-a 注释/测试（逻辑
零改动），主仓 .venv 运行 `pytest tests validation -q`：
**1039 passed in 803.67s，exit 0**（1024+15）。定向 round43+44+45+P3-a：79 passed
（64+15），exit 0。开发声称 1024 passed（980+44）与
新增 15 项合计口径一致（1024+15=1039）。

## Manifest 独立重算

隔离 worktree 独立 build_manifest()：55 文件，
freeze_round round43_p3_spoof_getattr_fetched（本轮未触
冻结文件，holdout_integrity 不在 55 内），重建与落盘
validation/FROZEN_SHA256.json 逐字节一致，SHA256
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
drift={}。Round44 PASS 与 55 文件 manifest 保留不变。
git diff f5954fa..f593bc3 共 6 文件 406+/5-，扫描无
密钥/token/.env、无 TODO/FIXME、无网络/子进程/eval/
exec 新增，无 V2/formal/supervisor/systemd/正式 DB
文件，无信号/参数逻辑变更。

## P0-P3 关闭证据

- P0/P1/P2：无新增、无遗留（本轮范围）。
- 第44轮交叉审计 P3（BaseException 未结构化）：CLOSED
  ——探针 27/36→36/36、全量复跑、定向 64 passed。
- 第44轮审计 P3-a（int/>4096 over-flag 规则未明确）：
  CLOSED——规则明文定版（上）、15 项回归锁定、探针
  边界项 pre/post 均过、逻辑零改动。
- ae25903 新增 P3x2（本复核不重复定级）：_must_propagate
  深嵌套组 RecursionError / 敌意 .exceptions 未结构化传播；
  自定义 BaseException 伪装 __class__=KeyboardInterrupt
  过度传播。均 fail-closed。
- 既有残余（ae25903 §2 残余组 5/5 已核，本复核实测一致）：
  fetched 值标签可迭代对象中途抛自定义 BaseException 经
  _as_label_list（只 except Exception）向上传播未结构化；
  无计数/放行风险。既有残余不变：get 仅对
  其他戳抛错且零行不检出；__getattr__/TOCTOU 明文接受；
  入口预检副作用面已注释披露（真实调用调用方
  get/迭代，非无副作用）。

## 状态口径

holdout 1/13 只计数未看未 fetch（满 13 完整日 +
evaluator 达标才按 Round44 预注册评估，不提前）；
滑点双池 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN
0/100；真实环境五项 NOT VERIFIED；十二层 PASS 6 /
PARTIAL 6 / FAIL 0；策略负结果不变，测试 PASS 非盈利；
**NOT DEPLOYABLE**。

## 提交与下一轮

本审计提交只含本轮文件：本报告、
validation/holdout_integrity.py（仅 P3-a 规则注释）、
tests/test_round45_p3a_fetched_disclosure.py、
AUTONOMOUS_DEVELOPMENT_STATUS.md /
AUTONOMOUS_PIPELINE_QUEUE.md / DAILY_REPORT_20261231.md
追加条目；四脏文件不提交。commit 见 git log（本报告
落盘时 HEAD 待提交，提交号由主 agent 以 git log 为准，
不在报告内自引）。未上传 GitHub（主 agent 统一）。
下一轮 Round46 候选：ae25903 P3x2（_must_propagate
迭代式遍历+守卫 .exceptions、伪装 KI 真实类型判定）与
标签迭代 BaseException 结构化/残余接受；holdout 自然
积累、P8 等 frank、
滑点等真实样本，均不自动推进部署。
