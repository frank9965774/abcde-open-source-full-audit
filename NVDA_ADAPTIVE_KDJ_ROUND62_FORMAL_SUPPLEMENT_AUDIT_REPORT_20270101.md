# Round62 formal supplement 独立审计报告（2027-01-01）

结论：**NOT PASS（本补充范围）**。无 P0/P1；**P2 x1**：frank 正式命令的
绑定判据「每一有效 run < 5.0s」在 load4 未达标（见 §1），开发已如实
披露 FAIL、未冒充 PASS，但判据未达标即不能 conditional 放行关闭；
新 P3 x5（§8）。其余审计项（优化 exact-preserving、P3-b/c/d/e、
rv20 F1 失败、new-data 协议、closure9/collect1732、manifest/
holdout/隔离/冻结）经独立探针与定向复跑成立。基线 82ec793，
预注册 6113272（父=82ec793，只含预注册文件），开发 eec5552
（父=6113272）；提交图序证明预注册在代码之前，墙钟先后
NOT VERIFIED（时间戳作者可设，继承主审计 P3-c）。NOT DEPLOYABLE；
holdout 2/13 只计数未读；P8 0/100 BLOCKED_HUMAN；真实滑点 n=0
NOT VERIFIED；RF_low RETIRED_CANDIDATE/FROZEN_FAILED_BASELINE
未动；KDJ 金叉 RETIRED_AS_DIRECTION_PREDICTOR
RESEARCH_FEATURE_ONLY，sep 未升级；rv20 RESEARCH_FEATURE_ONLY；
L1/L4/L5/L6/L8/L11 PARTIAL。审计未改开发代码、未触碰 4 个
CRLF-dirty validation CSV、未上传 GitHub。

## 1. P3-a 性能证据（逐次 <5s 口径，load4 FAIL 属实）

审计逐条复算 `perf_formal_results.json`（overall=FAIL，冻结
90%/300/2bp/2c/5.0s 未动，每条件每集 10 runs 逐次记录
seconds/loadavg/mem/exceeds_limit，环境快照 PID+ppid+cmdline+
class before+after 齐全，内部自洽：max/exceedances/verdict/
flag 逐项重算一致）：

- idle：small max 1.088s、sine max 0.522s，0 超限 PASS；
- load3：small max 3.498s、sine max 1.811s，0 超限 PASS；
- **load4：small 3/10 超限（5.506/5.315/5.584，max 5.584s），
  其余 7 次 2.403–3.517s，verdict FAIL**；sine max 1.705s PASS；
- concurrent-full：small max 1.160s、sine max 0.571s PASS
  （自启 full pytest，note 明示 pid/cmd/事后终止）；
- interim concurrent（主审计全量并发期）：small max 3.555s、
  sine max 0.978s，10/10 <5s，复算一致；
- 先前尝试 5/10 max9.285、9/10 max6.893、1/10 max5.230 已在
  evidence label 披露，未隐藏/删除/改标。load4 超限集中前 3 次
  的解释（CPU quota 瞬态）只是解释、非豁免，报告未用其放行。

审计自测（当前环境，非 load4）：small13 三次 0.902/0.914/0.854s、
sine13 0.523/0.497/0.497s，结果均为 None（无 near-dup 误报）。
load4 判据在现有证据下 **FAIL**，此为 P2 阻断项：须在 load4
每一 run <5.0s 的新证据下复审，或由 frank 明示改判据；审计不
以 median/环境豁免替代。附带披露问题见 P3-1（idle 时 loadavg
3.25 且有 6 个 monitor 进程，「idle」仅指无 burner/无 pytest；
concurrent 自启 pytest 仅预热 5s 且无 CPU 时间增量证明其处于
满载执行期，small 均值约 0.95s 明显快于 interim 的约 2.6s，
快照只能证明进程存在）。

## 2. 优化 exact-preserving 与检测（39/40、截断、镜像）

代码核对（evaluator.py diff）：整数 ratio bin `floor(5000y/x)`
与宽度 1/5000 窗口的双相邻 bin 上界论证等价（闭区间长度=bin
宽至多触 2 bin）；affine stride-2 两阶段（首 120 行子集必要
条件：子集 inlier 数 >= 子集 n - miss_budget，阶段 2 补全至
完整 stride-2 决策）；ratio stride-5 样本（**报告误写
stride-4**，代码与提交信息为 stride-5，见 P3-1）；lag bin-first、
sign-window cache（缓存基值不被 `<<=` 修改）、lazy order/anchor
（同值）、concentrated_count 列表化+deficit 早退（早退时
groups={}，唯一调用方仅在 concentrated>=needed 时用 groups，
已核对）均为必要条件筛或同值变换，不改变 >=90% 决策；
冻结参数未动。检测集审计独立复跑 11/11 全真（exact copy、
39 edits refused / 40 pass、prefix/suffix/mid 截断 320、
390-vs-300、负斜率镜像、1bp rescale refused、独立 sine/
small-step pass）；审计自有变体：散布编辑 38/39 refused、
40/41 pass（边界精确），prefix/suffix/mid 300 截断 refused，
镜像截断 320 refused，affine 1.01x+2 refused，small-step
exact/trunc300 refused。stride-mismatch bug 被 round57 回归
抓出后修复的披露与现有回归通过一致（定向复跑见 §7）。

## 3. P3-c 分类与 chunked runner

classify_process：shell launcher 提及 pytest 判 shell、真实
`python -m pytest`/`pytest` 判 pytest、supervisor/collector
判 monitor、grep/vim 提及 pytest 判 other（修复主审计 P3-b 的
子串假阳性面），own+ancestor 排除，快照 PID/cmdline/class
before+after 齐全；evaluate_criterion 改为 every-run<5.0
（恰 5.0 FAIL、空 runs FAIL、环境不豁免），审计探针确认。
chunked：built-in retry 上限 3、逐 attempt 记录、totals 只用
final attempt 计一次、OOM(-9/137)/timeout/ordinary/nonzero
分类存在。但审计探针发现：`classify_failure(0, "…Killed…")`
与 exit0 含 MemoryError 均误判 oom_killed（OOM 检查在 passed
之前），普通失败输出含 Killed 字样亦误判；reconciliation 的
collected_inferred 由 accounted 定义，discrepancy 恒为 0
（OOM-only 探针 collected/accounted/discrepancy=0/0/0），
对账为同义反复，未执行节点只命名到 unit 级（已披露但不构成
数量对账）；parse 的 error/errors 双键可双计。归 P3-2/P3-3，
不影响本轮数值结论（chunked 未被用来冒充全量）。

## 4. P3-b/d/e

unknown/missing rv_state 排除两组、comparison_group 缺键不崩、
K/D missing 时 golden=None（未知非 0）且 golden 增量 R2 同子集
（golden_missing_n 当前 0）、sep/golden all-missing/过少行/
奇异/常数结果/<2 cluster 返回显式 unavailable（None+reason）、
缺失价格特征行排除不插补、Spearman 排除 None 对（<3 返回
None）、Holm None 保持 None 且计入 family size m、empty
transition 返回 None 字段、deviation_log=[] 与
cross_round_label=EXPLORATORY 已入两份 results metadata，
审计探针逐项确认（rv_state(None)=None、holm([0.001,None,0.04])
=[0.003,None,0.08]、近奇异设计判 singular_design）。
零当前影响审计独立字段级 diff（82ec793 vs eec5552 两份
results）：仅新增字段（r58 golden 同子集 3 字段 x3 切分 +
deviation_log/EXPLORATORY；r61 deviation_log/EXPLORATORY），
**无任何估计/CI/p 变更**；新 sha256 r58 1b0d99d5…、r61
b88a056d… 与报告一致。p_floor 6dp 存 0.001（精确
2/2001=0.0009995，靠 k/B/公式恢复）已披露。残余：
_transition 缺 rv_state 键仍 KeyError、unknown state 行计入
share/p_future 分母；empty-bin 无真合成测试（测试只查已存
n>0 与 empty transition）。归 P3-5。当前数据路径不触发。

## 5. rv20 下一阶段（F1 失败如实）

`rv20_next_results.json` sha256 63b94b9d… 与报告一致；
primary Holm-6 由存储 p_raw 独立重算逐项相等，p 由
k/B 按 2*(k+1)/2001 复算一致。F1 cross-day（19 对）估计
0.2474（审计由 cross_day_rows 重算 Spearman 一致）
CI[-0.2113,0.6147] 覆盖 0、Holm 0.305847，**FAILURE 如实
保留**，跨日振幅持续性未建立。F2 0.2275 Holm0.011994
（P1/H-C 重复已标注）、F3 MAE -0.2776、F4 MFE 0.2918、
F5 0.1582（P3 重复）、F6 0.0901（P6 重复、proxy 非滑点）
Holm 均 0.006，均为振幅/重复信号，无方向/候选/仓位规则；
bin 成本网格失败全报（rv_low n=5 gross -10.54bp、slip5
-22.64bp；rv_mid slip5 -3.21；rv_high slip5 -9.04；fee
2.1bp），rv_low train13 fwd15/30 n=0 的脆弱性已披露；
真实滑点 NOT VERIFIED n=0。结论 RESEARCH_FEATURE_ONLY
与预注册一致，未夸大。注：Holm 由 6dp 存储 p_raw 计算
（非未舍入值），影响 <=1e-6 量级；F1 day-block 以 day t
为块、相邻对共享 t+1 依赖未完全刻画，CI 仅探索口径。

## 6. new-data 协议、closure9/collect、manifest/holdout/隔离

协议：append-only、SHA256、带时区 collection timestamp、
完整性计数、预定首 20 complete days（390/0/0/0/0）、
incomplete 按规则排除替换、no-peeking、假设/代码在窗口
关闭前预注册、deviation log；validator 仅合成 fixture
测试，未采集新数据、未读 holdout。审计攻击探针：非法日历
日期 20270230 被接受为 complete、垃圾 timestamp 只要以
时区后缀结尾即接受、同一 SHA 两日期接受、supersede 可在
窗口关闭后把首日改 incomplete 并由第 21 日顶替（window
成员可变）、no-peeking/预注册时序代码不强制。协议文档
成立，validator 完备性不足，归 P3-4；正式采集前须补。
closure9：9/9 exit0（round54/54supp/55/56/57/58/59/60/62
actual-closure 节点逐个记录）。collect-only raw：1732 节点
（tests 1122 + validation 610，唯一无重复，formal 新增 14），
尾行「1732 tests collected」一致。manifest55 由
test_round62 内含校验（f77b7b1c、drift={}），定向复跑通过。
holdout 2/13 只计数（HOLDOUT_CUTOFF 守卫在、assert_no_holdout
调用在），顶层 CLAIM/results 不存在。diff 扫描：无密钥/
token/.env/券商/下单/网络代码（broker 等仅隔离声明与
collect 清单中的测试名），无 TODO/placeholder/假实现，
特征/目标定义未动，无未来函数变更。4 个 CRLF-dirty CSV
未提交，sha256 16280370…/403c8ac4…/f13cfdc0…/9c2e4179…
与提交信息一致，`git diff --ignore-cr-at-eol` 为空。

## 7. 测试复跑（披露口径）

审计定向复跑（SYSTEM venv）：tests/test_round62_formal.py +
tests/test_round62.py = **49 passed in 9.20s**。开发声称
directed+regression 498 passed 未全量复跑；**eec5552 代码
的全量 tests+validation 从未运行**（主审计 1718 是 82ec793
代码），预注册「full 若资源允许、否则 chunked 命名未执行」
在本补充未执行任一，collect1732+closure9+directed 为现有
证据，归 P3-5。审计未做 load4 性能复测（判据已由开发证据
FAIL，复测不能推翻已记录超限）。

## 8. 定级

- **P2-1（阻断关闭）**：P3-a 绑定判据 load4 every-run<5.0s
  未达标（3/10 超限 max5.584s）。披露诚实、无冒充，但正式
  命令判据未满足，本补充 NOT PASS；须 load4 全 <5.0s 新证据
  复审或 frank 明示改判据。
- P3-1 性能证据完备性：报告 ratio stride 误写 4（代码 5）、
  evaluator 注释残留 stride-4、perf_benchmark.timed median
  硬编码 sorted[1]（runs!=3 时错）、idle loadavg3.25+monitor
  定义、concurrent 无 CPU 活跃证明。
- P3-2 chunked：exit0/普通失败含 Killed/MemoryError 误判
  OOM、reconciliation 同义反复恒 0、error/errors 双计面。
- P3-3 classify 假阴性：env/timeout/uv 前缀的真实 pytest
  判 other；mypython 假阳性面。
- P3-4 new-data validator：非法日期/垃圾 timestamp/同 SHA
  多日期接受、supersede 可变 window 成员、no-peeking 不强制。
- P3-5 残余：_transition 缺键 KeyError 与 unknown 分母、
  empty-bin 无合成测试、queue/status/daily 未按预注册更新、
  eec5552 全量/chunked 未跑。
- 继承未关闭：主审计 P3-a 动态导入残余四式（本补充未触
  corecap，未处置）、预注册墙钟 NOT VERIFIED、p_floor 舍入约定。

## 未验证 / 边界

load4 判据 FAIL（已验证未达标）；eec5552 全量未跑；真实
环境/滑点（n=0）/P8（0/100）/holdout 表现（2/13 只计数）
未验证未读；rv20 仍旧 20 日探索非 OOS、无候选。
NOT DEPLOYABLE。Raw 由主协调处理，审计未上传、未改开发代码。
