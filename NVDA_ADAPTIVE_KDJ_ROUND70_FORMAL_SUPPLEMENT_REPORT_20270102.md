# Round70 formal supplement（2027-01-02）

结论：**PASS conditional，NOT DEPLOYABLE。** 无 P0/P1/P2；
Round69 formal A-P3-1/2/3 与 L1 P3-a..d 共 7 项已处置并经
两路独立审计验证；新 P3 下轮处置（见 §5）。

隔离：只操作本仓库；不连 V2/V3.6 系列/券商，不下单，
不读 holdout 内容（3/13 count-only），不创建 H1-H4 结果，
旧数据未包装 OOS。NO_NEW_DATA_COLLECTED。P8 0/100
BLOCKED_HUMAN，真实滑点 n=0 NOT VERIFIED。

## 1. 版本与合并

- 基线 6392142（Round69 formal 已整合主线 049503d，
  L1 审计 f015a2f、formal 审计 f886d38 均已落地，
  两分支无需再合并，代码 disjoint 已核）。
- 预注册 e0eb948 → 开发 d01b8b6 → 开发报告 8e1d1ee →
  独立审计 eddc884（PASS conditional）。
- 另一路独立审计（独立 worktree，分支
  round70-audit-20270102，commit 1d3d623）：自构造探针
  122 项 base 对照，PASS conditional，新 P3x3。
- 主区 dirty ALL.txt（sha256 aa4d9b8d…2710d2）+ 3
  untracked 原样保留，未 reset/clean/force。
- manifest55 f77b7b1c drift={}，改动文件不在冻结清单。

## 2. A-P3-1/2/3 处置

- A-P3-1 invocation：argv[0] basename pytest/py.test
  （含 .exe）、-m pytest、-mpytest、-mpy.test、py.test
  路径形式全检出并注入结构化 nonce 插件；atexit 伪造
  success/failure summary 不能改 counts/failure_class；
  参数仅含 pytest 字样 fail-closed structured_invalid
  永不 passed。残余见 §5。
- A-P3-2 deselected：plugin testscollected 改报
  deselect 前总数；-k 部分/多条件/--deselect/-m marker
  计数如实，全部 deselect 与空文件 exit5 保留
  deselected、nonzero_exit 永不 passed，未执行不计
  passed，矛盾记录拒绝。
- A-P3-3 error accounting：setup/teardown/collection/
  call/混合如实计数 ordinary_failure；exit0 空选中
  更严拒绝；exit1 partial、exit2 无 error、exit3/4、
  os._exit 无记录、timeout、记录缺失全 fail-closed；
  error 永不计 passed。
- 结构化记录：per-run nonce + 外部临时文件 + schema/
  重复键/截断/尾随/partial 拒绝保留；恶意 in-process
  test 若读到 nonce/path 仍可伪造——完整性非测试诚实
  的密码学证明，继续披露。

## 3. 测试

- 定向 test_round70 62 passed（基线 42F/20P 复现）。
- 回归 458 passed。
- 全量 tests+validation 单进程开发端 2292 passed
  1158.92s exit0；审计端独立复跑 2292 passed
  1226.55s exit0（真实进程 exit code 单独记录）。
- 审计探针：149 项 base 67/149 → fixed 139/149
  （10 hunt 新 P3）；另一路 122 项 core 90/91
  （1 探针写法误，复核通过）。

## 4. 性能 240 次

冻结 90%/300 根/2bp/2 分钱/5.0 秒不变。
- attempt1（2027-01-01 16:14 UTC）：240 次，
  load4 sine 1/10 超限 max 5.085s，FAIL 保留；
  期间审计全量 pytest 并发（环境快照可证，不豁免）；
  且 --out 路径写法错误致 JSON 未落盘，逐次记录
  以日志为准，如实披露。
- attempt2（16:38 UTC，审计全量结束后）：
  experiments/round70/perf_round70_attempt2.json
  （sha256 c5b6bb83…e0d556）+ perf_attempt2.log，
  6 形状 x idle/load3/load4/concurrent x10 = 240，
  overall PASS，0 超限。load4 max：small 4.069s
  （余量 18.6%，历史 4.914s）、sine 4.179s、
  modal 0.906s、flat 2.017s、unequal 1.997s、
  truncated 2.821s。concurrent share 0.1876，
  proof_level=active_not_full_core，非满核证明。

## 5. 新 P3（下轮，未 CLOSED）

两路审计 hunt 合并去重：
1. 未检出形式残余：PYTEST.EXE/PyTest/pytest-3.13/
   -m pytest.__main__/env·sh 包装/未知命令 stdout
   仍可伪造 passed；_run_once([]) IndexError。
   内部调用方只有 [PY,-m,pytest]，不可达。
2. error 计数无上界、exit1 双 error 可掩盖未运行、
   exit2 保留 passed 无恒等式、skipped-only exit0
   class=passed、exit4 counts 丢弃；均永不判
   error/空选中 passed。feed falsy-source READY/
   reason 未校验。
3. forming bar volume 外部变异 inf：flush 拒绝但
   on_tick rollover/next-minute 路径仍发 inf-volume
   completed bar；aggregate ticks 无界。

继承不变：预注册墙钟 NOT VERIFIED、动态导入四式
ACCEPTED、p_floor 六位披露、append-order 口径。

## 6. 七项状态

CODE_SECURITY CONDITIONAL / ENGINEERING_TESTS
CONDITIONAL / PERFORMANCE PASS（attempt2，attempt1
FAIL 保留）/ DATA_INTEGRITY CONDITIONAL
（NO_NEW_DATA_COLLECTED）/ STRATEGY_VALIDATION
NOT VALIDATED / REAL_ENVIRONMENT NOT VERIFIED /
DEPLOYMENT NOT DEPLOYABLE。
