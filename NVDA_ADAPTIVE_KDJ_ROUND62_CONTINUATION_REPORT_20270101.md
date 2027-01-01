# Round62 continuation 开发报告（2027-01-01）

基线 a6ae928（merge；主审计 d0727b5 PASS conditional 原范围；
formal supplement 预注册 6113272、开发 eec5552、审计 e022db5
**NOT PASS**，唯一 P2：load4 every-run <5.0s FAIL small 3/10
超限 max5.584s；新 P3x5）。本续作预注册 00117d0（代码/测量
之前提交）。**开发不自称审计 PASS**，待独立审计。
NOT DEPLOYABLE；隔离不连 V2/券商、不下单；holdout 2/13
只计数未读；P8 0/100 BLOCKED_HUMAN；真实滑点 n=0
NOT VERIFIED；RF_low RETIRED/FROZEN、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、rv20 RESEARCH_FEATURE_ONLY
（F1 失败不变）均未动；冻结 90%/300 根/2bp/2 分钱/5.0s
未改，策略未改。主区 dirty（ALL.txt modified + 3 untracked，
sha256 开始/结束核对一致）与 CRLF validation CSV 未碰未提交；
独立 worktree/分支 round62-continuation-20270101；
未上传 GitHub（协调者做 Raw）。

## 1. 性能（frank 正式命令：每有效 run <5.0s）

剖析：small13 热点为 affine 样本分组（_conc_lists
16781 次/轮、append/setdefault 约 185 万次）、ratio
stride-5 bin Counter、sign；sine13 为 lag screen。
idle small 基线约 0.85–0.89s，load4 缩放约 6 倍
（~1.5 CPU quota + 4 burners），故 idle 须显著降低。

exact-preserving 优化（检测决策逐项不变）：
- _conc_lists/concentrated_count：2 元组直算、双指针窗
  扫描替代逐元 bisect、groups 懒建（仅通过路径，排序后
  键序与旧版一致）；
- affine stage1 120→140 行（同为 stride-2 样本子集，
  stage2 补全至完整 stride-2 决策，最终决策不变；
  small13 stage1 通过 2663→758/14118 offsets）；
- stage1 按 A close 分组只依赖 (A 日, start)，缓存复用
  跨 B 日/offset（1183 组 vs 14118 次重分组），每 offset
  只拉取 B 值、deficit 早退；
- **组合预筛**（screened 模式）：per-x 窗宽
  max(2*tol, |x|*ratio_window) 的 concentration 对
  modal/ratio/affine 三判据均为必要条件（modal 窗宽 0、
  affine 2*tol、ratio 固定 x 时 y 区间长 |x|*2bp），
  deficit>miss 证明三判据均 <90%，跳过三扫描；同一次
  拉取给出 affine stage1 决策。sub-90% screened shares
  仍为下界（组合拒绝 offset 可能降低），>=90% 检测与
  refusal detail 精确；diagnostics 模式不启用、shares
  与基线逐项一致（差分 80 对：决策 0 mismatch、
  diagnostics 0 mismatch、screened shares 本样本 0 diff）；
- ratio sample size 公式化 ceil(overlap/5)、ub 循环；
  sign 内联同公式；删死代码 diff_counters/diff_shared；
  multiset shared 精确早退；stride-4 残留注释改正为
  stride-5（P3-1）。

检测证明：detection 11/11（exact copy、39 edits refused /
40 pass、prefix/suffix/mid 截断 320、390-vs-300、负斜率
镜像、1bp rescale refused、独立 sine/small pass）+
散布编辑 38/39 refused、40/41 pass + 截断 300
prefix/suffix/mid refused + 镜像截断 320 refused +
affine 1.01x+2 refused + small exact/trunc300 refused +
交替偏移 rescale copy refused（tests/
test_round62_continuation.py）。

正式证据（每条件每集 10 次逐次记录 seconds/loadavg/
mem/PID，环境 PID+cmdline+class before+after，burner
PID 记录；无环境豁免、无中位数绑定）：
- attempt1（优化中途，idle/load4）：
  `experiments/round62/perf_continuation_attempt1.json`
  idle small max1.205 sine0.496 PASS；**load4 small
  7/10 超限 max5.304 FAIL**、sine max1.904 PASS。
  如实保留，未删除/改标。
- attempt2（最终代码，四条件）：
  `experiments/round62/perf_continuation_results.json`
  overall **PASS**（判据达标，非审计 PASS）：
  idle small max0.717 sine0.543；load3 small max4.295
  sine1.900；load4 small max4.414 sine3.204；
  concurrent-full small max1.181 sine0.545；每条件
  0 超限。concurrent 自启 full pytest pid 记录，
  CPU 时间增量 0.53s + alive 证明活跃执行（P3-1）；
  idle 定义明示（无 burner/无其他 pytest，monitor/
  loadavg 记录非豁免）。load3 small 后两次 4.096/4.295
  与 load4 max4.414 显示 quota/外部负载下裕量约 12%，
  如实披露，不声称裕量充足。

## 2. 审计 P3x5 处置

- P3-1 性能证据：timed median 任意 runs 正确（原硬编码
  sorted[1]）；idle 定义明示；concurrent CPU-time delta
  证明；stride-5 注释改正。报告误写 stride-4 为历史
  报告问题，本报告以代码 stride-5 为准。
- P3-2 chunked-recon-tautology：exit0 含 Killed/
  MemoryError 文本判 passed；普通失败含 Killed 不判
  OOM（OOM 须 SIGKILL -9/137 或非零退出+MemoryError）；
  parse error/errors 只取最后出现值不双计；
  reconciliation 分母为独立 collect-only 节点表
  （全局或 per-row collected_nodes），discrepancy 可非零、
  未执行节点逐个命名；无分母时 discrepancy=None 不冒充
  0。chunked main 先 collect 再逐文件跑，subchunk 同。
- P3-3 classify-prefix：env/timeout/uv run/uvx/nohup/
  nice/stdbuf 包裹的真实 pytest 判 pytest；mypython/
  python-config 不判 pytest（python/pypy 版本名正则）；
  包裹 shell 仍 shell；grep/vim 提及仍 other；
  supervisor 路径的真实 pytest 判 pytest。
- P3-4 newdata-validator：非法日历日期 20270230 拒绝；
  collected_at 须 ISO-8601 带时区可解析（垃圾+时区后缀
  拒绝）；同 SHA 两日期拒绝；窗口关闭后 window_dates
  冻结，window 成员 supersede 拒绝
  （window_member_frozen），其余 append 正常记账不改
  window；no-peeking 时序 validator 不能强制，明示
  不声称强制。未采集新数据、未读 holdout。
- P3-5 transition/queue-full：_transition/_excess 缺键/
  未知状态不 KeyError，未知行排除 share/matrix p/
  p_future 分母并计数 excluded_*；r61 results 重跑
  字段级 diff 仅新增 known_n/excluded_* 9 字段、
  估计/CI/p 零变更（新 sha256 241ffd94…）；
  _bin_risk 抽取 helper，空 bin n=0 全 None 合成测试；
  queue/status/daily 已更新（见 §4）；全量见 §3。

## 3. 测试 / closure / collect / manifest / holdout

- 定向：test_round62_continuation + formal + round62
  = 59 passed；round57/58/61 回归 142 passed +
  1 failed（r61 results 过期，更新后该节点 passed）。
- closure9 单独逐个：9/9 exit0
  （`experiments/round62/closure9_continuation_results.json`）。
- collect-only 保存：
  `experiments/round62/collect_only_continuation_raw.txt`
  1742 节点唯一（1732 + continuation 10）。
- 全量 chunked per-file（112 文件，5 批；batch0 中途
  cell 替换中断于 49 文件后分批续跑，retry 计一次）：
  **1742 passed / 0 failed / 0 skipped / 0 errors**，
  独立分母 1742、accounted 1742、discrepancy 0、
  row 节点与 collect 节点逐项一致、无未执行节点
  （`experiments/round62/chunked_continuation_results.json`）。
  chunked 非单进程全量，如实标注。
- manifest55：test_round62 内含校验通过
  （f77b7b1c、drift={}，定向内）。
- holdout 2/13 只计数：HOLDOUT_CUTOFF 守卫与
  assert_no_holdout 调用在，顶层 CLAIM/results 不存在，
  experiments/round51_oos 无 claim/result 文件。

## 4. queue / status / daily

AUTONOMOUS_PIPELINE_QUEUE.md、AUTONOMOUS_DEVELOPMENT_STATUS.md、
DAILY_REPORT_20270101.md 已追加本续作条目（预注册/开发
SHA、性能 attempt1 FAIL + attempt2 PASS 判据、P3x5
处置、全量 1742、manifest/holdout、NOT DEPLOYABLE、
Raw 待协调者）。

## 未验证 / 边界

独立审计未做（不自称 PASS）；load4 裕量约 12%，外部
负载下仍可能超限（attempt1 与历史 FAIL 已披露）；
真实环境/滑点 n=0/P8 0/100/holdout 表现未验证未读；
rv20 旧 20 日探索非 OOS、无候选；L1/L4/L5/L6/L8/L11
PARTIAL；继承项（动态导入残余四式、预注册墙钟
NOT VERIFIED、p_floor 舍入约定）未处置。NOT DEPLOYABLE。
