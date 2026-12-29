# NVDA Adaptive KDJ 独立只读审计第九轮报告（2026-12-29）

任务：NVDA_ADAPTIVE_KDJ_INDEPENDENT_AUDIT_ROUND9_20261229
审计员：独立只读审计（不信任开发者测试，亲自复跑 + 代码审查 + 只读探针）

## 最终结论：NOT PASS（未通过）

存在 **1 项未关闭 P0**（双 canonical home 重定向，见 P0-5 复核），
另有 P1 若干。系统仍 **NOT DEPLOYABLE**。本报告不构成审计通过，
不得据此解除任何安全门、接入 V2/券商或下单。holdout 仍 0/13
未查看任何表现，滑点两池 n=0，P8 BLOCKED_HUMAN 0/100。

## 审计基线（先记录，后审计）

- git HEAD：`800e8dd356f22e1863bc46f9f9de3c33472fc998`
  （任务所述第八轮整改 7f2a5e1 + 105a556 之上多一个 DB 并发提交
  800e8dd，只改 database/store.py + 新增 6 测试 + 文档；
  database/store.py 不在 42 文件冻结清单内，见新问题 N-6。）
- 工作区状态（审计开始时，非审计员造成，未触碰）：
  `M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`、
  `?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
  `?? docs/label_replacement_record.md`。
- 冻结清单：`validation/FROZEN_SHA256.json` 42 文件，
  SHA256 `88196b5967c522e7f0d000026e58050501111e7a8a79b6bf84e360a4173e9b8f`，
  与任务/注册表修正案一致；审计员独立重算：42/42 文件哈希
  （含 evaluator 常量归一化）全部匹配，清单自身 SHA ==
  代码常量 EXPECTED_MANIFEST_SHA256，`_drift()` 返回 {}。
- holdout 数据家 `~/.local/share/adaptive-kdj/data/holdout`
  仅 DATA_MANIFEST.json，holdout_days_accumulated=0，
  evaluation_status=NOT_EVALUATED_ACCUMULATION_ONLY，未查看表现。
- 只读纪律：未修改被审计代码/测试/协议/registry/冻结清单；
  全量测试在 /tmp 临时副本（git archive HEAD）运行；
  唯一仓库写入为本报告文件。未接 V2/券商、未下单。
- 审计执行限制（诚实声明）：原计划的综合攻击脚本在执行中因
  服务重启被终止且无输出、/tmp 被清空，本轮未重跑该脚本。
  因此令牌导入、底层函数直调、各阶段强制终止等攻击项以
  **代码审查 + 独立复跑开发者故障注入测试 + 只读探针** 为据，
  未亲自执行攻击的项明确标 NOT VERIFIED，不冒充已攻击验证。
  此限制本身也使本轮不能给出 PASS。

## 全量测试独立复跑（第 10 项）

- /tmp 副本（git archive 800e8dd）：`pytest tests validation -q`
  **383 passed, 1 failed**（257.42s）。
- 唯一失败 `tests/test_oos_ablation_fixes.py::test_store_path_guard`：
  副本位于 /tmp/audit9/repo，ROOT.parent=/tmp/audit9，
  Store 路径护栏放行了兄弟目录路径，随后 sqlite 因目录不存在
  抛 OperationalError 而非预期 ValueError。同一测试在真实
  仓库位置单独复跑 **1 passed**。即 384 项跨位置合计全过，
  但非单次全量全过；且暴露护栏强度依赖 checkout 位置（N-7）。
- 开发者自报 378（105a556）+ DB 并发 6 = 384，与复跑计数吻合。

## P0/P1 逐项复核

### P0-1 样本门纯计数 — PASS（附 P1 残余 N-2）
代码审查：`_count_e1_e15_ns_full` 纯计数、count_only 不计算/
不存逐笔 PnL、聚合 net/fees=None；NOT_READY_SAMPLE 与
INCONCLUSIVE_FINAL 只披露 n_min+short，E23 claim 前只
validate/count。开发者故障注入测试（monkeypatch 绩效函数
抛错、计数等价、无绩效键递归扫描）在全量复跑中通过。
残余：直接调用 `run_days(count_only=True)` 的返回逐笔含
`exit_reason`（STOP_LOSS/TAKE_PROFIT/SIGNAL_SELL）+signal_idx
+score，可推断逐笔结果类别，属 outcome 泄露面（N-2，P1）；
`_count_e1_e15_ns_full` 私有名可导入得全计数（已声明残余）。

### P0-2 one-shot 链完整（E19/E20/E23/策略门）— PASS（附残余）
代码审查：E19/E20 diagnostic、E23 固定文件 claim 前校验
（坏文件 BLOCKED_E23_INPUT 不烧 claim）、E24/E25、策略门
（net@2bp>0 AND gross PF>1 AND 滚动 7 日窗 >=4/7 AND
net@5bp>0）均在同一 claim 内、令牌上下文内计算；True
不授权。相关测试全量复跑通过。
残余（已声明、未消除）：通用管线函数本地可调用
（multiday.run_grid / backtesting.run_pipeline 无护栏，
slippage pool_stats 可直调，_outcome/barrier 等底层函数
无护栏）；私有令牌名/_evaluate_for_test 可导入（N-3）。
本地代码层非密码学保证，维持声明。令牌导入攻击本轮
NOT VERIFIED（未执行，见执行限制）。

### P0-3 E18 双条件 — PASS
代码审查：verdict = A_same_batch net@2bp > C net@2bp AND
median C entry rise > median A entry rise，含
future_conditioned/tradable_at_entry=False 披露；
双条件单测全量复跑通过。

### P0-4 冻结清单 drift — PASS（附 P2 残余）
独立重算 42/42 哈希匹配、清单自 SHA 双向锁、传递闭包
41 文件全部在清单内（unfrozen=[]）、`_drift()`={}。
改依赖/改清单同步条目阻断的开发者测试全量复跑通过。
残余：experiments/REGISTRY.md 不在清单、不参与 drift
校验，改注册表文本不阻断（协议 dict 与 criteria 已冻结，
风险为文档层，N-6 P2）；database/store.py 在冻结后变更
（800e8dd）不触发 drift，因不在评估器传递闭包内，
drift 门范围仅评估链，须明示。

### P0-5 API/路径重定向 — **FAIL（P0 未关闭，新证据）**
公开 evaluate() 无参、env 四变量指向非 canonical 时
BLOCKED_PATH_REDIRECT、父目录符号链接逐级拒绝：代码与
测试均成立。但 **canonical home 有两个且可由 HOME 切换**：
本机 passwd 家=/root，workspace 家=/home/hatch，
`_canonical_homes()` 两者都收，`_canonical_home()` 接受
env HOME 命中任一。审计员只读探针实测（未创建任何文件）：
- HOME=/home/hatch → 数据家 /home/hatch/.local/share/...、
  锚 /home/hatch/.adaptive_kdj_holdout_anchor，redirect=None
- HOME=/root → 数据家 /root/.local/share/...、
  锚 /root/.adaptive_kdj_holdout_anchor，redirect=None
- HOME 未设置 → 同 /root 路径，redirect=None
- HOME=/tmp/fake → redirect=HOME（正确阻断）
即切换 HOME（或 cron 环境丢 HOME）即换一整套数据家+锚，
把积累日复制过去可第二次 one-shot 评估；积累
（fetch_holdout 仍 env 可重定向）与评估、备份锚
（deployment/backup.py 用 Path.home() 随 HOME 变）
三处口径不一致，可分叉积累/锚。此为实际部署环境可达
路径，非假想。**P0 未关闭，审计 NOT PASS。**
修复方向（本轮不修复）：canonical home 只能有一个
权威值（部署时固定写入代码/配置并纳入冻结），HOME
命中另一候选也应 BLOCKED_PATH_REDIRECT；积累/备份/
评估三处统一同一解析。

### P1-1 交易日历/OHLCV/时间戳 — PASS（附 P2）
NYSE 2026-2027 假日/提前收盘表、20270702 全日、
20271231 开市、>2027 fail-closed、time_key 与 time_et
逐根一致、volume 空拒绝、load_day 一致校验：代码与
测试成立。残余：全日 volume=0、恒定价格的合成日仍可
计数（无数据源真实性认证，伪造日只能靠程序纪律，
N-5 P2）；护栏时间戳只查首/末根，中间根 post-cutoff
或 ts=0 可绕时间戳检查（内容哈希仅精确匹配，扰动
一 tick 即失效，已声明变换副本残余，N-4 P2）。

### P1-2 实例锁/Windows — PARTIAL
Linux flock 非阻塞、失败者不 claim、双进程恰一胜：
测试全量复跑通过。Windows msvcrt 分支仅假 msvcrt
单测，原生 Windows / WSL2 **NOT VERIFIED**（维持声明）。

### P1-3 claim 状态机 — PASS（附 P1 窗口 N-1）
CLAIMED→COMPUTING→RESULT_WRITTEN、双 claim、锚-only
同目录续跑、异目录拒绝、result no-overwrite（os.link）、
RESULT_WRITTEN 后删 result 仍拒、续跑核 day 集/SHA/
E23 SHA/清单 SHA/holdout_dir：代码与测试成立。
窗口：result 已 link 但 claim 状态尚未同步
（仍 COMPUTING）时若进程被杀且 result 被删，下次评估
按崩溃续跑重新计算——状态机无法区分"算前崩溃"与
"结果已产生后被删"。正常完成（已同步）后删 result
被拒。N-1，P1。各阶段强制终止攻击本轮 NOT VERIFIED。

### P1-4 INCONCLUSIVE 抑制 — PASS
cap 样本不足绩效不计算不披露、E23 只给池计数；
递归键扫描测试全量复跑通过。

### P1-5 锚备份/恢复/迁移 — PASS（附双家残余）
锚入备份、恢复锚先行+回滚、异锚不覆盖、ANCHOR_MISSING
显式警告、mkstemp：代码与测试成立。但备份锚目录由
Path.home() 解析，与评估器 canonical 不一致，
HOME 切换时备份可能备份/恢复到另一套锚（并入 P0-5）。
锚损坏/丢失拒绝：测试通过。删数据家+锚两者仍可
 defeating 本地锚（已声明残余，git+已发布 SHA 为外部锚）。

### P1-6 矩阵更新 — FAIL（P1，文档过期）
docs/L1_L12_ACCEPTANCE_MATRIX.md 仍写全量 354 tests、
第八轮口径，未更新至 378/384 与审计修复/DB 并发状态；
L10 标 PASS 但 database/store.py 已在冻结后变更。
矩阵与现状不一致，须更新（N-6）。

### P1-7 部署链 — PARTIAL / NOT VERIFIED
Linux 干净安装为第六轮证据引用，本轮未重跑 pip；
Windows 原生/WSL2/真实 VM 替换恢复 NOT VERIFIED。

## 新问题分级（修复队列，本轮不修复被审计代码）

- **N-0 P0**：双 canonical home 可由 HOME/未设置切换
  数据家+锚（P0-5 详述）。修复：单一权威 home 冻结，
  三处（评估/积累/备份）统一解析，另一候选命中即阻断；
  补 HOME=/root、HOME 未设置、双家复制日攻击测试。
- **N-1 P1**：result link 后、claim 同步前崩溃+删 result
  可续跑重算。修复方向：result 写入前先同步
  RESULT_WRITTEN 意图状态或 result 存在性外部锚定。
- **N-2 P1**：count_only 直调返回逐笔 exit_reason/
  signal_idx/score，outcome 类别泄露。修复：计数路径
  只返回聚合计数，逐笔行不出模块。
- **N-3 P1（已声明残余重申）**：私有令牌/
  _evaluate_for_test/_count_e1_e15_ns_full 可导入；
  run_grid/run_pipeline/pool_stats 等通用入口无护栏。
  程序性封堵非密码学保证，维持声明，勿宣称已防。
- **N-4 P2**：护栏时间戳只查首/末根；guard_records
  只认 str 时间戳（epoch/datetime 绕过护栏层，
  下游校验是否拒绝未验证）。
- **N-5 P2**：零 volume/恒定价合成日可计数；
  无数据源真实性认证。
- **N-6 P2**：REGISTRY.md 不入冻结/drift；矩阵过期
  （354）；database/store.py 冻结后变更不在 drift 范围，
  范围须在报告/矩阵明示。
- **N-7 P2**：Store 路径护栏强度依赖 checkout 位置
  （/tmp 副本放行兄弟目录），测试在副本位置失败。
- **N-8 P2**：E4 计数全局改写 oa.TP/SL，线程并发不安全
  （跨进程有评估锁，进程内线程无护栏）。

## E1-E25 评估链状态

E1-E15 适配器 verdict + E16/E17/E21/E22 vs baseline +
E18 双条件 + E19/E20 diagnostic + E23 两池 n=0
INSUFFICIENT_DATA（REAL/PAPER_DEMO 均 n=0，校准门
n>=100 且 >=30/侧）+ E24 成本分解 + E25 diagnostic +
策略成功门，全部同一 one-shot claim 内；样本门纯计数；
INCONCLUSIVE 全抑制。探索结论不变、全负不选参；
费用 4.20 美元/轮，滑点 2/5/10bp 口径不变。
holdout 0/13，未达门、未查看表现。

## L1-L12 矩阵（审计口径）

PASS 6（L2/L3/L7/L9/L10/L12）/ PARTIAL 6
（L1/L4/L5/L6/L8/L11）/ FAIL 0，与矩阵文件一致；
但矩阵数字过期（354，实际 384），L4 P8 0/100
BLOCKED_HUMAN、L11 真实时间常驻/VM 恢复
NOT VERIFIED、L5 样本外无正期望。工程 PASS 不等于
策略可部署，NOT DEPLOYABLE 不变。

## 未验证环境

Windows 原生、WSL2、真实 VM 替换恢复、真实时间常驻：
NOT VERIFIED。令牌导入/底层直调/各阶段强制终止攻击：
本轮未执行（执行限制），NOT VERIFIED。Linux 干净安装
本轮未重跑 pip，引用第六轮证据。

## 修复队列（下一轮，按序）

1. N-0 单一权威 home + 三处统一 + 攻击测试（P0，
   关闭前审计不得 PASS、holdout 不得达门评估）。
2. N-1 claim/result 窗口；N-2 count_only 聚合化。
3. N-6 矩阵/注册表口径更新；N-4/N-5/N-7/N-8。
4. 补执行本轮未执行的攻击项（令牌/直调/强制终止/
   双进程并发/备份迁移）并留证据后，再申请复审。

## 密钥扫描

本报告写入后以密钥模式（token/secret/password/api_key/
私钥头等）扫描，结果见交付记录；报告不含任何凭证。
