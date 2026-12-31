# 第39轮开发报告（2026-12-31，北京时间）

开发方报告，待独立审计，不自称 PASS。基线 HEAD 60cf4b0
（第38轮独立审计 PASS，开发 8369e53+9bd35bf），分支
autonomous-12layer-20261229。本轮唯一任务：修复第38轮
审计新增 P3x2。最高隔离不变：不接入/修改 V2、四版本、
formal executor、supervisor、systemd、正式 DB；不连
券商、不下单、不付费。NOT DEPLOYABLE 不变。

## 探针复现（修复前，基线代码实跑）

自写探针（3 根 pre-cutoff ts 的 bars，内容哈希为唯一
拒绝依据）：

- P3-a：正序 bars 被内容哈希 ValueError 拒绝；逆序
  bars[::-1] 与置换 [b1,b2,b0] 均 PASSED 未拒绝——
  顺序敏感哈希可被改标+重打 ts+重排绕过，复现确认。
- P3-b 非结构化崩溃（全部 fail-closed）：
  guard_bars(123) TypeError；guard_days([123]/[None])
  AttributeError；guard_days(None)/guard_day_bars(None)/
  guard_rows(None)/guard_rows(123) TypeError；
  guard_day_bars([123]) TypeError（解包）；
  guard_day_bars(['ab']) 按字符解包误拒；
  中途抛错 iterable 在 _check_bars / guard_days 外层
  RuntimeError 传播，is_complete_day / day_row 同样
  RuntimeError；bars=[123] 在 holdout_hashes 为空时
  静默放行（有哈希时才结构化拒绝）。

## 修复

### P3-a 顺序无关多重集哈希

- 新增 holdout_guard._multiset_digest(packed)：定宽
  40 字节打包记录排序后 SHA256。任意置换同哈希；
  重复条目保留为独立记录（多重集语义），无 XOR/加法
  抵消，[A,A,B]≠[A,B,B]≠[A,B]≠[A,A,B,B]（测试锁定）。
- 守卫侧 _bars_content_hash 与已积累日文件侧
  _holdout_content_hashes 共用同一函数同步变更。
- 与冻结清单关系：内容哈希摘要仅内存计算、从不落盘，
  无已存储指纹被作废；单 bar/空摘要与旧顺序哈希
  相同。SIGPURIFY 协议哈希（EXPECTED_PROTOCOL_SHA256）
  未动，未静默改冻结协议。代码文件变更触发既有
  refreeze 流程（见下）。

### P3-b 条目级结构化拒绝

- _check_bars：bars 物化捕获一切异常（非 iterable 与
  中途抛错 iterable 均结构化 ValueError，绝不部分
  消费后误判）；OHLCV 哈希无条件计算，bars=[123] 等
  条目级畸形即使 holdout_hashes 为空也结构化拒绝。
- 新增 _materialise_entries：guard_days / guard_day_bars /
  guard_rows / guard_records 外层容器物化（None/str/
  bytes/dict/非 iterable/中途抛错均结构化拒绝），
  条目逐项校验（guard_days/guard_rows/guard_records
  非 dict 条目拒绝；guard_day_bars 条目须可解包为
  二元组、str/bytes/dict 条目拒绝）。
- guard_bars 不再 list() 预转换，容器校验进
  _check_bars：guard_bars(123) 结构化拒绝；None/[]
  仍正常放行。
- fetch_holdout.is_complete_day：中途抛错 rows 返回
  False；holdout_integrity._as_label_list：中途抛错
  返回 []（不完整、不计数），绝不部分计数。

## 测试

新增 validation/test_round39_order_insensitive_hash_guard.py
+14 测试（与历轮同目录；任务口径 tests/ 与 validation/
全量均跑）：全排列逆序/置换拒绝、文件侧哈希与置换
bars 匹配、重复条目多重集、非 holdout 内容不误拒、
条目级畸形结构化拒绝、guard_bars 非 iterable、中途
抛错 iterable（守卫/is_complete_day/day_row）、
generator 容器等价不回归第38轮。

- 定向：round39+round38+round28+round31 共 46 passed
  1.29s；evaluator+round39+round38 共 30 passed 41.26s。
- 全量：`.venv/bin/python -m pytest tests validation -q`
  （BODY 口径写 tests -q，沿用历轮 tests+validation
  口径并在此注明）实跑 **928 passed in 656.76s，
  exit0**（914+14 新增）。注：首轮全量在约 6 分钟时
  因运行时重启中断、无结果，系测试运行可幂等重跑，
  上述为完整重跑结果。一次通过，无失败修复轮。

## 重冻结（holdout_guard/fetch_holdout 在冻结55内）

freeze_round 改 round39_order_insensitive_hash_guard；
55 文件，manifest SHA256
0dc82ab15c7daf1ffee1881a9acf8049bdc0b35e1b5bf18688ddcafab467d598
（取代 ce78ff46d95cba365803ef29992285b206bf071d71bced2738e18d02f92cb4c9），
evaluator EXPECTED_MANIFEST_SHA256 同步后复跑 freeze
SHA 不变，_drift()={} 实测，旧 SHA 在 .py/.json 中
零残留。experiments/REGISTRY.md、
docs/L1_L12_ACCEPTANCE_MATRIX.md 追加第39轮条目同步
新 manifest。新增测试文件不在冻结清单，清单仍 55。

## 独立自审（本轮 diff）

- 占位/假实现：diff 扫描 TODO/FIXME/NotImplemented/
  placeholder 零命中。
- 未来函数：不涉及信号/窗口逻辑；守卫只加强拒绝方向。
- 隔离：无 V2/四版本/formal executor/supervisor/
  systemd/正式 DB 接线；不连券商、不下单、不付费。
- 密钥：diff 扫描凭证模式仅命中既有函数参数名 token
  上下文行，无 token/密钥值。
- 三脏文件未碰未提交，sha256 前后一致：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
  docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。

## 状态口径（未看表现）

holdout 1/13（本轮主 Agent 已 fetch：written=[]，
20261230 为当前 ET 日不积累，未看表现）；滑点双池
n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100；
真实环境五项 NOT VERIFIED；NOT DEPLOYABLE。
待独立审计，不自称 PASS。
