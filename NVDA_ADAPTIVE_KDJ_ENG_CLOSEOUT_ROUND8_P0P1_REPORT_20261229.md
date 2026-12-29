# NVDA Adaptive KDJ ENG-CLOSEOUT 第八轮 P0/P1 关闭报告（2026-12-29）

结论：第七轮独立审计 **P0x5 / P1x7 本轮逐项整改并有故障注入
测试证据**；系统仍 **NOT DEPLOYABLE**，独立复审未做（本轮为
整改轮，不自称审计通过）。holdout 积累 **0/13**（数据家
`~/.local/share/adaptive-kdj/data/holdout` 仅 DATA_MANIFEST.json，
complete_days=0，未查看任何表现），滑点 REAL/PAPER_DEMO 两池
n=0 INSUFFICIENT_DATA，P8 BLOCKED_HUMAN 0/100。隔离完整：不接
V2/券商、不下单、不改正式策略。注：第八轮 soak 报告
（e026fd8，`..._ROUND8_REPORT_20261229.md`）为并发轮次，本报告
用 `_ROUND8_P0P1_` 区分，未覆盖其文件。

## P0 逐项关闭证据

### P0-1 样本门纯计数
- `validation/e1_e15_adapter.py::count_e1_e15_ns` 重写为纯计数
  路径：候选普查只取信号时特征 + 子组归属标签（E5 类别为已
  声明 outcome-adjacent 标签），fwd30 只贡献存在标志与 E5
  阈值布尔；E2/E9/E3/E4 用新增
  `oos_ablation.run_days(count_only=True)`（入场/出场序列与
  账户状态不变，但逐笔 PnL 字段从不计算/存储、聚合 net/fees
  为 None）只数笔数与 STOP_LOSS 次数。不再调用
  `compute_e1_e15`，claim 前不计算任何绩效值。
- 全部 n_*/fwd_n_* 纳入等待门；样本不足返回
  NOT_READY_SAMPLE，返回体经递归键扫描无绩效字段。
- 测试：monkeypatch compute_e1_e15/score_decomposition/
  macd_stats/group_stats/enrich/candidates/summarize 全部抛错
  时计数路径仍工作；计数结果与 compute 路径 n/fwd_n 逐项
  等价（3 合成日）；count_only 与正常模式交易序列逐笔一致
  且无 PnL 键。

### P0-2 one-shot 链完整
- 同一次 claim 输出新增：E19 消融 + E20 敏感性
  （`e19_e20_diagnostic`，diagnostic_only）、E23 滑点校准
  （固定文件 `e23_fill_records.jsonl` 于 holdout 目录，claim
  前校验、坏文件 BLOCKED_E23_INPUT 不烧 claim；无文件=两池
  n=0 INSUFFICIENT_DATA）、E24 成本分解 + E25 消融（unified
  by_tf 内）、策略成功门。
- 策略成功门定义（REGISTRY 本轮修正案冻结，达门前写明）：
  baseline gate-ON 管线 run_days；PASS iff net@2bp>0（逐日
  equity net 之和）AND gross PF>1 AND 滚动 7 日窗 >=4/7 正
  （13 日恰 7 窗，字面 4/7）AND net@5bp>0（5bp 稳定正冻结
  bar）。单独 PASS 不授权部署。
- 独立入口封堵：`compute_e1_e15`、`signal_purification.run`、
  `unified_signal_groups.run`、`warmup_sensitivity`、
  `k50_decomposition` 对 2026-12-28 后 day_bars 一律拒绝，
  除非评估器 claim 内显式 `_via_one_shot_claim=True`（代码
  审查可见）。各模块 main() 只加载已触碰 20 日探索集；
  holdout_status/fetch 只计数/积累。残余：通用管线函数
  （run_pipeline/run_days 等）本地代码层面仍可被任意调用，
  one-shot 是程序+锚机制而非密码学保证，已声明。

### P0-3 E18 entry-rise 判据
- verdict 改为注册表口径：A_same_batch_as_C net@2bp > C
  net@2bp（同批 same trades）AND median C entry rise >
  median A entry rise（复用 group_stats 既有
  entry_rise_vs_signal_close_med_pct 端点）；行内含
  future_conditioned/tradable_at_entry=False 披露。
- 测试：net 条件成立但 rise 条件不成立 -> success=False；
  两条件成立 -> True。

### P0-4 drift 外部冻结清单
- 新增 `validation/FROZEN_SHA256.json`：含 evaluator 本体 +
  全部传递依赖（AST import 图自动枚举，运行时覆盖校验，
  新增 import 未冻结即阻断）+ deployment/backup.py，共
  **40 文件**。清单自身 SHA256：
  `5c5d7fbc8316f8e01dc75553cab4c16861a0cd5ac173878bf258c1c0de2a131b`
  已写入 experiments/REGISTRY.md 本轮修正案锚定（文件不能
  含自身哈希，外部锚=注册表/报告 SHA + git）。
- 本轮 evaluator 改动后清单同步重冻（`validation/
  freeze_manifest.py`，holdout 未达门前冻结动作，已声明）；
  达门后改任一冻结文件或清单 -> BLOCKED_PROTOCOL_DRIFT。
- 测试：清单覆盖闭包逐项断言；临时改一冻结依赖文件内容
  -> drift 检出、还原后干净；清单删一条依赖 -> 
  unfrozen_dependency 阻断。

### P0-5 API 重定向
- 公开 `evaluate()` 无任何参数（权威 holdout_dir() + 固定
  home 锚）；测试注入改走 `_evaluate_for_test(directory,
  anchor_dir)`，命名/文档明确仅测试用，main 不暴露。既有
  测试全部迁移。
- 符号链接护栏：holdout 目录/锚目录/claim/result/锚文件
  任一为符号链接 -> BLOCKED_SYMLINKED_PATH；day CSV 符号
  链接不计数；E23 记录文件符号链接拒绝。
- 测试：签名无参 + 传参 TypeError；三类恶意符号链接路径
  全部拒绝。

## P1 逐项关闭证据

- **P1-1 交易日历**：complete_days 内置 NYSE 2026-2027
  假日表（来源注释：NYSE 官方假日表，含 observed 日）+
  提前收盘日表（210/211 根形状仅提前收盘日计数）；重复
  日期 stamp 整日拒绝；OHLC 补 high<low、open/close 越界
  [low,high]、非有限（NaN/inf）、负 volume、time_key
  严格 60s 步进校验。测试：假日文件/非提前收盘日短形状
  拒绝、提前收盘日短形状接受、三类坏 OHLC 拒绝。
- **P1-2 实例锁**：锚目录 flock 非阻塞锁，失败者
  CONCURRENT_EVALUATOR_REFUSED 安全退出不 claim。测试：
  持锁时评估被拒且无 claim；双进程并发续跑恰一胜者。
- **P1-3 claim 崩溃恢复**：claim 含 claim_id + 状态机
  CLAIMED->COMPUTING->RESULT_WRITTEN（双 claim 同步原子
  更新）；崩溃后续跑条件：双 claim 存在且 claim_id 匹配、
  无 result、day 集/SHA/E23 SHA 与 claim 一致；result
  no-overwrite 原子写（os.link），恰一份；result 已存在
  永拒。测试：预置 CLAIMED 双 claim 续跑成功只产一份
  result 且状态落 RESULT_WRITTEN；并发续跑恰一胜者。
- **P1-4 INCONCLUSIVE_FINAL**：cap 样本不足时绩效**不
  计算、不披露**，result 只留 counts/status/day SHA/
  claim_id/清单 SHA/E23 池计数。测试：30 合成日结果与
  落盘 JSON 递归键扫描无绩效字段。
- **P1-5 锚入备份**：deployment/backup.py 纳入锚目录
  claim_*.json（anchor/ 前缀，manifest 校验）；恢复时锚
  写回锚目录，已有不同锚永不覆盖/降级（force 也不行），
  相同锚 no-op；anchor_dir=False 时档案含锚则拒绝恢复
  而非静默丢锚。测试：临时 home 备份->异地恢复后锚仍
  生效拒绝评估；异锚恢复抛错。部署测试加隔离 fixture
  不触真实 home 锚。
- **P1-6 矩阵更新**：docs/L1_L12_ACCEPTANCE_MATRIX.md 更新
  至第八轮（354 tests、holdout 整改、部署状态）。
- **P1-7 部署链**：Linux 干净安装第六轮已有实测证据
  （git archive + deploy/install.sh 真实 pip + fingerprint
  pinned_match + backup/restore），本轮复核引用未重跑 pip；
  Windows 原生 / WSL2 / 真实 VM 替换恢复 **NOT_VERIFIED**
  （写入矩阵与 REGISTRY，不伪造）。

## 故障注入测试
新增 `validation/test_eng_closeout_round8_p0p1.py` **22 项**：
纯计数不调用绩效、计数等价、count_only 序列一致、
NOT_READY_SAMPLE 无绩效字段、conclusive 接线（E18/E19/E20/
E23/策略门/E24/E25，门计数 stub 仅为到达 conclusive 分支，
已注明）、E18 双条件、独立入口拒绝 holdout 日期、清单覆盖/
改文件 drift/删依赖 drift、API 无参、三类符号链接、假日历/
提前收盘/坏 OHLC、实例锁、claim 崩溃续跑、双进程并发续跑、
锚损坏拒绝、锚丢失拒绝、目录迁移删 in-dir 仍被锚拒、
INCONCLUSIVE 抑制、锚备份恢复。合成数据临时目录构造，
交易日生成避开周末与 NYSE 假日。
既有测试迁移：test_holdout_evaluator / round5 / round6 改
`_evaluate_for_test`、合成日避假日、INCONCLUSIVE 期望改无
verdicts；round6 compute 合成日改 cutoff 前标签；
test_deployment 加锚隔离 fixture。

## 测试结果
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  第一遍 **354 passed**（147.78s）；第二遍 **354 passed**（149.00s）。
  基线 332 + 新增 22 = 354。
- 偶发失败本轮未复现；历史嫌疑（perf 硬阈值等）风险保留，
  不宣称根治。

## E1-E25 链状态
E1-E15 适配器 verdict + E16/E17/E21/E22 vs baseline + E18
same-trades/entry-rise + E19/E20 diagnostic + E23 两池
n=0 INSUFFICIENT_DATA + E24 成本分解 + E25 diagnostic +
策略成功门，全部在同一次 one-shot claim 内输出；样本门
纯计数；INCONCLUSIVE 全抑制。探索结论不变全负不选参；
费用 4.20 美元/轮，滑点 2/5/10bp 压力口径不变。

## L1-L12 矩阵
PASS 6 / PARTIAL 6 / FAIL 0（口径不变，数字已更新至
354 tests 与第八轮状态；L11 soak 第八轮证据在案，真实
时间常驻/VM 恢复仍 NOT VERIFIED）。

## 未解决 / 残余风险（诚实声明）
- 独立复审未做：本轮整改不自称审计通过，需下一轮独立
  只读审计复核 P0/P1 关闭。
- 删除数据家 + 锚目录两者仍可 defeating 任何本地锚；
  git 冻结 + 已发布清单/result SHA 为最终外部锚。锚入
  备份降低迁移丢失风险，不消除主动删除。
- 通用管线函数本地可调用（见 P0-2 残余）；入口护栏是
  程序性封堵 + 代码审查可见性，非密码学保证。
- E23 记录供应路径为固定文件约定，尚无真实成交记录；
  两池 n=0，校准结论 INSUFFICIENT_DATA。
- Windows/WSL2/真实 VM 恢复 NOT_VERIFIED；P8 人工标注
  0/100 BLOCKED_HUMAN；holdout 0/13，达门前不得查看表现。
- 策略期望仍无正证据，NOT DEPLOYABLE 不变。

## 下一轮
独立复审本轮 P0/P1 关闭；每小时积累 holdout；P8 等 frank
集中标注；达门（>=13 日 + 全 n>=30）后 one-shot 评估一次。

---

## 审计修复节（第八轮独立审计 NOT PASS 后整改，2026-12-29）

结论更新：第八轮整改经独立审计判定 **NOT PASS**；本节为针对
审计 8 项必修的整改记录。修复后状态 = **待独立复审**，不自称
PASS。holdout 仍 **0/13**（未查看任何表现），系统仍
**NOT DEPLOYABLE**，隔离不变（不接 V2/券商、不下单）。原报告
上文保留不改；其中与本节冲突的口径（如 `_via_one_shot_claim=
True`、清单 SHA 5c5d7fbc…、NOT_READY/INCONCLUSIVE 披露全计数、
20270702 提前收盘、20271231 假日）已被本节取代。

### 逐项修复

1. **P0-5 env 重定向**：公开 `evaluate()` 权威 holdout/锚路径
   在代码中由 canonical home（passwd 家目录 / workspace 部署
   家目录，env 不可信）固定解析；`ADAPTIVE_KDJ_HOLDOUT_DIR`/
   `ADAPTIVE_KDJ_HOME`/`XDG_DATA_HOME`/`HOME` 任一指向与默认
   数据家不一致 → `BLOCKED_PATH_REDIRECT`，在创建/读取任何
   文件前拒绝。探针实测 `HOME=/tmp/fake evaluate()` 返回
   BLOCKED_PATH_REDIRECT 且 /tmp/fake 未被创建（不建锚不评估）。
   父目录符号链接逐级组件检查拒绝（BLOCKED_SYMLINKED_PATH）。
   测试注入仍走 `_evaluate_for_test`。
2. **P0-2 flag 钥匙**：新增 `validation/holdout_guard.py` 私有
   令牌+上下文管理器，`_via_one_shot_claim=True`（或任何非令牌
   值）与不传同等拒绝；评估器仅在 claim 烧毁后进入令牌上下文。
   `collect_trades`/`collect`/`group_stats`（两处）/`run_days`/
   `run_day`/`summarize`/`calibrate`/`candidates`/`enrich`/
   `cand_stats`/`cost_decomposition`/macd `stats` 对 post-cutoff
   输入同样护栏拒绝。`count_only` 计数路径除外且逐笔只留
   `day/signal_idx/score/exit_reason`（去掉 entry_ref/fill/qty/
   fee/exit 价与时点），per-day 只留计数。改标防护：bar 自身
   时间戳 post-cutoff 即拒（与标签无关）；OHLCV 内容哈希与已
   积累 holdout 文件比对命中即拒（改标+改时间戳仍拒）。
   残余声明：日期改标无法密码学防，变换/扰动过的副本、import
   私有令牌名仍是本地代码层残余，非密码学保证。策略门抽纯
   函数 `_strategy_gate_verdict` 并补已知 PASS/FAIL 单测（含
   每条 FAIL 条件与 flat 日集成 FAIL）；E23 坏文件
   BLOCKED_E23_INPUT 不烧 claim、有记录时 claim 内校准
   （n=1 INSUFFICIENT_DATA）均有测试。
3. **P0-4 清单自改**：运行时校验 `FROZEN_SHA256.json` 自身
   SHA == 代码内 `EXPECTED_MANIFEST_SHA256`；evaluator 在清单
   中的哈希按常量归一化计算（避免哈希不动点循环），改
   evaluator 常量即被清单 SHA 校验抓住，双向锁。
   `freeze_manifest.py` 纳入清单（共 42 文件，含新
   holdout_guard.py）。新清单 SHA256：
   `88196b5967c522e7f0d000026e58050501111e7a8a79b6bf84e360a4173e9b8f`
   （已同步 REGISTRY 修正案）。测试：改冻结文件+同步改清单
   条目 → 仍 drift 阻断（frozen_manifest_sha256 不符）。
4. **P0-1/P1-4 outcome 计数**：claim 前/NOT_READY_SAMPLE/
   INCONCLUSIVE 不再披露 n_cont/n_false/n_sl 及 primary 分组
   计数，只披露每 tf/实验单一 `n_min`+`short` 布尔
   （primary_gate/e1_e15_gate）；公开 `count_e1_e15_ns` 同样只
   返回脱敏摘要，全计数仅评估器内部私用。E23 claim 前只
   validate/计数（`validate_records`），不调用 calibrate
   （monkeypatch 抛错测试证明）；INCONCLUSIVE 的 E23 池计数
   来自校验计数，不算统计。EVALUATED_ONCE（claim 后）才披露
   全计数。
5. **P1-1 日历**：20270702 改全日（移出提前收盘表）、20271231
   改开市全日（移出假日表）；日历覆盖外年份（>2027）拒绝计数
   fail-closed；`time_key` 与 `time_et` 逐根一致（ET 日期+
   时分）；volume 空/缺失拒绝计数；`load_day` 与校验一致
   （OHLC/volume/time_key 校验，坏文件抛错）。
6. **P1-3 状态机**：锚-only 崩溃窗口（锚在、in-dir claim 缺、
   无 result）仅在 claim 所指目录内可重建 in-dir claim 续跑
   （异目录仍按迁移拒绝）；result 已存在永拒且先同步锚/in-dir
   状态为 RESULT_WRITTEN（锚缺失时重建烧毁锚），删 result 后
   仍拒；续跑核 claim 内 frozen_manifest_sha256 与 holdout_dir
   （及原有 day 集/SHA/E23 SHA）。
7. **P1-5 锚备份**：恢复时锚先于数据 swap 写入，swap 失败
   回滚新建锚（回滚失败则锚保持烧毁，安全方向）；
   `create_backup` 锚缺失/禁用时备份 manifest 含显式
   `anchor_warning=ANCHOR_MISSING…` 与 `anchor_files_included`
   字段，不静默；恢复 tmp 用 mkstemp（预置符号链接 tmp 无法
   重定向，victim 文件实测未动）。
8. **P1-2 fcntl Windows**：条件导入，Windows 走 msvcrt.locking
   非阻塞锁（假 msvcrt 单测覆盖获锁/争用）；原生 Windows 仍
   NOT_VERIFIED，不伪造。

### 测试
新增 `validation/test_audit_fix_round9.py` 24 项（env 四变量
参数化、父符号链接、True 无效全入口、count_only 字段、改标/
内容哈希、策略门 PASS/FAIL、E23 坏文件/不预校准/有记录校准、
清单自改、脱敏披露、日历、状态机、锚备份、Windows 锁）。
既有测试迁移：round8 计数改私有全计数+脱敏断言、合成日改
真 pre-cutoff（改标 post-cutoff 已被拒）、INCONCLUSIVE 改
gate 字段断言；E23 合成记录日期改 2026-12-28（post-cutoff
记录公开 calibrate 已被护栏拒绝）。
全量 `.venv/bin/python -m pytest tests validation -q` 连跑
1 次：**378 passed**（251.53s；基线 354 + 新增 24）。

### 残余风险（诚实声明）
- 独立复审未做：本节整改不自称审计通过，待复审。
- 本地锚固有残余不变：删数据家+锚、变换副本、import 私有
  名、通用管线函数（run_pipeline 等）本地可调用，均非密码学
  保证；git 冻结+已发布清单/result SHA 为外部锚。
- canonical home 含 workspace 部署家目录候选（本 VM passwd
  家目录与数据家不一致）；把整个 checkout 复制到伪造 home
  下运行不在防护范围（同删锚残余）。
- Windows/WSL2/真实 VM 恢复 NOT_VERIFIED；P8 0/100
  BLOCKED_HUMAN；holdout 0/13；策略无正期望证据，
  NOT DEPLOYABLE 不变。
