# NVDA Adaptive KDJ 第23轮独立审计报告（2026-12-30）

审计对象：HEAD fd32b0f 第23轮开发（注释修复 + 5 文档一致性
测试，开发全量 637 passed，manifest
46891d5c09ff58b2b36665b03bb6640e25d5dabbbe5ff4eb0f4516766427a69e）。
边界：NOT DEPLOYABLE，不连券商、不下单、不部署；holdout
未看表现、未调参；P8 未伪造标签。三脏文件（M
NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、??
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、??
docs/label_replacement_record.md）未覆盖、未清理、未提交。

结论：**第23轮范围 PASS**。第22轮审计新 P3（旧行内注释与
lock 阶段不回滚语义矛盾）已关闭；无新 P0/P1/P2。保留
1 项 P3 观察（见 §5）。系统整体仍 NOT DEPLOYABLE，真实
环境五项全部 NOT VERIFIED 未执行。

## 1) 前一审计已核实项（来源：前一审计子 Agent 交接，本轮
## 收尾未重复全量复跑，原文纳入）

- AST/字节码等价核对：注释/docstring 改动未改变锁语义，
  行为代码等价。
- 旧措辞三条清除：_acquire_lock_pinned 旧行内注释
  「rolls back the same components」、_release_created_dirs
  「Success path」docstring、模块 probe35 lock-open 举例
  均已更正为 lock 阶段绝不回滚、仅释放记录、留可能为空
  anchor 的新语义（probe35 段另有 1 句无阶段限定，记 P3
  观察，见 §5）。
- manifest 独立重算：47 文件 drift={}，与
  46891d5c09ff58b2b36665b03bb6640e25d5dabbbe5ff4eb0f4516766427a69e
  一致。
- 全量独立复跑：637 passed（765.85s）。
- 自写探针 18/18 如预期。

## 2) 文档一致性测试变异攻击（本轮收尾实测，临时副本）

方法：项目副本置于 /tmp/r23mut（排除 .venv/.git/大文件），
基线 validation/test_security_round23.py 5 passed（0.33s）；
逐项变异 validation/holdout_evaluator.py 后复跑该文件，
每项后恢复原文。主树未改动。

- 变异 A 改回旧措辞：将 _acquire_lock_pinned 新注释改回
  「a lock-stage refusal below rolls back the same
  components」→ **被抓**：2 failed / 3 passed（exit 1），
  test_no_stale_lock_stage_rollback_wording 与
  test_acquire_lock_pinned_states_release_not_rollback
  均失败。
- 变异 B 改语义关键词：「must NOT roll them back」→
  「must roll them back」且 _release_created_dirs docstring
  「never deleted here」→「deleted here」→ **被抓**：
  2 failed / 3 passed（exit 1），
  test_acquire_lock_pinned_states_release_not_rollback 与
  test_release_and_rollback_docstrings_agree 均失败。
- 变异 C lock 阶段加 rollback 调用：在 _acquire_lock_pinned
  内 _open_anchor_dir_fd 后插入
  `if False: _rollback_created_dirs(created)`（不可达，
  纯 AST 攻击）→ **被抓**：1 failed / 4 passed（exit 1），
  test_rollback_call_sites_component_stage_only 失败，
  额外调用者集合 {_acquire_lock_pinned} 被检出。
- 恢复原文后复跑 5 passed，文件与原文 diff 一致
  （RESTORED-IDENTICAL）。

判定：三类变异全部被文档一致性测试检出，无漏检。
注：子串/AST 断言只能锁已知措辞与调用点，全新同义改写
不在其保证范围内，属固有边界，非缺陷。

## 3) holdout / 滑点 / P8 只读核对（本轮收尾实测，未看
## holdout 表现）

- holdout：validation/holdout/ 仅 DATA_MANIFEST.json，
  holdout_days_accumulated=0、files=[]、
  evaluation_status=NOT_EVALUATED_ACCUMULATION_ONLY，
  即 **0/13**，未评估、未看表现。观察（P3 披露）：磁盘
  manifest generated_utc=2026-12-29T09:44:03Z，未反映
  开发报告所称 2026-12-30T03:36Z fetch 实跑时间戳；
  计数结论 0/13 不受影响，但 fetch 实跑在主树无落盘
  痕迹，后续轮次应使实跑与 manifest 时间戳可对账。
- 滑点：validation/slippage_calibration_results.json
  双池只读计数 REAL n=0（buy 0/sell 0）、PAPER_DEMO
  n=0（buy 0/sell 0），两池 calibration_status 均为
  **INSUFFICIENT_DATA**（门 n>=100 且每侧 >=30），未合并
  两池、未引用分布结论。
- P8：p8_label_pack_manifest.json status=BLOCKED_HUMAN、
  sample_count=100；p8_label_template.csv 100 行，
  human_label/confidence/reason/ambiguous/reviewer/
  review_date 全空（0 非空），即 **BLOCKED_HUMAN 0/100**，
  未伪造、未预填。

## 4) 真实环境五项计划补记核对（本轮收尾实测）

docs/REAL_ENVIRONMENT_VERIFICATION_PLAN.md：第23轮补记
「执行前冻结核对与批准失效」属实（执行前核 commit + 47
文件 manifest SHA 与批准材料一致、文档一致性测试通过；
批准绑定具体 manifest SHA 与环境规格，manifest/锁语义/
卷参数变更旧批准自动失效须重新批准；回滚为隔离停用 +
保留证据现场、不删数据、全新隔离环境重新批准）。五项
（真实容器部署 / 共享卷并发 / VM 替换恢复 / 常驻运行 /
断电持久性）逐项标题与 NOT VERIFIED 清单均标
**NOT VERIFIED**，计划头部明示本轮不执行；无任何一项
被记为已执行或 PASS。Windows/WSL2、lock 设备节点、
真实竞态/EACCES 亦 NOT VERIFIED。

## 5) 分项判定

- 旧注释矛盾修复（第22轮新 P3）：PASS，P3 关闭。
  保留 P3 观察：模块 docstring probe35 段「a refusal
  rolls them back in reverse order」一句无阶段限定，
  上下文为组件阶段、与行为不矛盾，但孤立阅读可误读为
  lock 阶段亦回滚；建议后续轮次补「component-stage」
  限定词，非阻塞。
- 文档一致性测试有效性（变异攻击）：PASS，三变异全抓。
- AST/字节码等价、manifest 重算、全量 637、探针 18/18：
  PASS（前一审计已核实，见 §1）。
- holdout 0/13 未看表现：PASS（计数核对）；fetch 时间戳
  对账缺口 P3 披露（见 §3）。
- 滑点 REAL/PAPER_DEMO n=0 INSUFFICIENT_DATA：PASS
  （如实披露，未合并、未下分布结论）。
- P8 BLOCKED_HUMAN 0/100：PASS（如实阻塞，未伪造）。
- 真实环境五项：NOT VERIFIED（全部未执行，计划补记
  属实）；真实竞态/EACCES/Windows/设备节点同
  NOT VERIFIED。
- FAIL：无。PARTIAL：无（第23轮范围内）。

系统维持 NOT DEPLOYABLE；holdout 0/13、滑点双池 n=0
INSUFFICIENT_DATA、P8 BLOCKED_HUMAN 0/100、真实环境
五项 NOT VERIFIED 未执行。不连券商、不下单、不部署。
