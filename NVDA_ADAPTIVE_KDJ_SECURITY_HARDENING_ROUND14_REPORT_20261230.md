# NVDA Adaptive KDJ 安全加固第十四轮报告（P2-7）

日期：2026-12-30（北京时间）
范围：仅 ~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM/ 本项目；与 NVDA V2 /
四版本 / formal executor / systemd / 正式 DB 完全隔离；不连券商、
不下单、不付费、不选参、不部署。
状态：开发方整改完成，**待独立审计，不自称审计 PASS**。
结论：**NOT DEPLOYABLE**。

## 背景

第十三轮独立审计 PASS（HEAD 0948edf），新遗留 P2-7：anchor 目录
路径为普通文件/fifo 时 `_acquire_lock` mkdir 抛 FileExistsError、
lock 路径为目录时抛 IsADirectoryError，未捕获直达调用方（无结构化
BLOCKED 返回、无 tmp_cleanup 披露）。副作用 fail-closed（不烧
claim、不建 result/claim、植入 tmp 与文件原样保留），但与 P2-6
结构化失败口径不一致。同类清扫前返回（并发拒绝/符号链接/平台不
支持）亦无 tmp_cleanup 披露。

修复前实跑复现（合成目录）：anchor_file / anchor_fifo 均 RAISED
FileExistsError，lock_dir RAISED IsADirectoryError，与审计描述一致。

## 本轮完成

1. `validation/holdout_evaluator.py`：
   - `_acquire_lock` 在任何 mkdir/open 前预检路径类型：anchor 路径
     及每个已存在祖先若为符号链接抛 ValueError、若存在但非目录
     （普通文件/fifo/其父为普通文件等）抛 NotADirectoryError；
     lock 路径若存在但非普通文件（目录/fifo/socket/设备）抛
     OSError 拒绝且绝不打开（fifo 打开可阻塞）。预检保证拒绝本身
     零创建零删除（不建中间目录）。
   - `_evaluate_core` 将 `_acquire_lock` 的 OSError（路径类型、
     竞态、权限）收敛为结构化返回
     `{"status": "BLOCKED_ANCHOR_PATH", "error": "<类型>: <消息>",
     "tmp_cleanup": {...not_run...}, "note": ...}`，仍在清扫/claim
     之前：不烧 claim、不计算、植入文件/tmp 原样保留，操作员修复
     路径后可重跑。
   - 同类清扫前返回统一补一致 tmp_cleanup 披露（优先补字段，非
     仅明示设计边界）：新增 `_tmp_cleanup_not_run(reason)` =
     `{"ok": False, "not_run": True, "reason": reason,
     "removed": [], "skipped_live": [], "skipped_directory": [],
     "failures": []}`，应用于 BLOCKED_UNSUPPORTED_PLATFORM
     (unsupported_platform)、BLOCKED_SYMLINKED_PATH
     (symlinked_path)、CONCURRENT_EVALUATOR_REFUSED
     (concurrent_evaluator)、BLOCKED_ANCHOR_PATH
     (anchor_path_error)、BLOCKED_PATH_REDIRECT (path_redirect)。
     ok=False 明示未验证 clean、不冒充清扫成功；一次性评估语义
     不变，清扫前拒绝均不烧 claim。
2. 新增回归测试 `validation/test_security_round14.py`（+10）：
   anchor 普通文件、anchor fifo、anchor 父路径普通文件、lock
   路径目录、lock 路径 fifo（只 lstat 不打开、不断言阻塞）、并发
   拒绝、符号链接 anchor、平台不支持（fcntl=None 模拟）、环境
   路径重定向、矩阵指针。核心断言：结构化 BLOCKED、tmp_cleanup
   not_run 披露、全树快照（路径+类型+内容 SHA256）零创建零删除、
   植入文件/tmp 原样保留、claim 未烧（修复路径后评估推进至
   NOT_READY 且仍无 anchor claim）。
3. 重冻结：改动涉及冻结清单内 holdout_evaluator.py 与
   freeze_manifest.py，按既有流程重冻结 47 文件
   （freeze_round=round14_p2_7_pre_sweep_path_types），
   EXPECTED_MANIFEST_SHA256 更新为
   f5e8a4e79eeb9668dad1dba964a68b924ebd50402dfccbd163c0ef1d95d6c787
   （替代第十三轮 b7defd8b…），复跑 freeze 工具 SHA 不变，
   `_drift()` 实测 `{}`，清单 47/47。
4. 文档：docs/L1_L12_ACCEPTANCE_MATRIX.md 指针更新至第十四轮
   报告（505 collected、+10 测试、新 manifest SHA，第十三轮历史
   段保留）；experiments/REGISTRY.md 新增 round14 amendment
   （含新 manifest SHA，E1-E25/阈值/手续费 $4.20/滑点 2/5/10bp
   不变）。

## 测试结果（原始摘要）

- 新增 round14 单跑：`10 passed in 0.86s`（文档指针更新后）。
- 定向安全回归（round14+13+12+11+10+round9 audit fix+evaluator，
  共 129 项）：`1 failed, 128 passed in 385.63s`——唯一失败为
  round14 矩阵指针测试在文档更新前被收集执行（时序问题，非代码
  失败）；文档更新后 round14 单跑 10/10 通过，上行即证据。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  第一次运行约 213s 时被 SIGTERM 终止、无输出（环境中断，非测试
  失败）；重跑单次完整运行 `505 passed in 494.98s (0:08:14)`，
  exit=0。
- 密钥扫描：本轮代码 diff 无 token/secret/password/api-key/私钥
  命中。

## 未完成 / NOT VERIFIED

- 本轮整改**待独立审计**，开发方不自称 PASS。
- holdout **0/13**：本轮主 Agent 已实跑 fetch_holdout，2026-12-29
  美股盘中未完整被正确拒绝，未查看任何表现；未达 ≥13 完整日 +
  主组 n≥30 前不做一次性评估。
- 滑点校准两池 **n=0**（REAL / PAPER_DEMO 均无真实记录，
  INSUFFICIENT_DATA）；手续费口径冻结 $4.20/往返，滑点 2/5/10bp
  仅为冻结假设，非实测。
- P8 人工标注 **BLOCKED_HUMAN 0/100**，regime 准确率未验证。
- Windows 原生 / WSL2：**NOT VERIFIED**（明确不支持，仅模拟拒绝
  路径已验）；真实容器部署、真实 VM 替换恢复、真实断电 fsync
  语义：**NOT VERIFIED**。
- 竞态窗口残留（披露）：路径预检与 mkdir/open 之间被植入异类
  路径时，mkdir/open 的 OSError 仍收敛为 BLOCKED_ANCHOR_PATH；
  但 mkdir(parents=True) 在极端竞态/配额下理论上可能已创建部分
  中间目录后失败，该竞态零创建未做故障注入验证，标
  **NOT VERIFIED**（预检覆盖全部静态误配/植入场景）。
- L1-L12 不变：PASS 6 / PARTIAL 6 / FAIL 0；策略无正期望证据，
  单日/历史回测不证明盈利。

## 结论

P2-7 已按结构化失败口径整改并有回归测试与全量通过证据；
holdout 0/13、滑点 n=0、P8 BLOCKED_HUMAN 0/100，系统
**NOT DEPLOYABLE**，待独立审计复审 P2-7 后再议。下一轮：
独立审计本轮；holdout 积累至 ≥13 完整日且主组 n≥30 后一次性
评估；P8 等 frank 集中标注。

## 独立审计（2026-12-30，主Agent续跑收尾）

审计子Agent亲自探针（/tmp/audit14/probe.py，全树快照路径+类型+内容SHA256，
植入tmp与planted.txt）28/29 PASS：anchor普通文件/fifo/socket、父路径普通文件、
lock目录/fifo/socket 全部结构化 BLOCKED_ANCHOR_PATH + tmp_cleanup
{ok=False,not_run=True,reason=anchor_path_error}，零创建零删除、植入原样、
claim未烧，修复路径后推进NOT_READY；符号链接/断链/lock链接/祖先链接/..经链接
全部 BLOCKED_SYMLINKED_PATH 零副作用；并发 CONCURRENT_EVALUATOR_REFUSED、
平台不支持模拟（Mock已披露）BLOCKED_UNSUPPORTED_PLATFORM、环境重定向
BLOCKED_PATH_REDIRECT 均带not_run披露。唯一未过：lock字符设备节点因容器禁止
mknod(EPERM)无法构造，NOT VERIFIED（与fifo/socket同走S_ISREG路径，未实测）。
diff逐项审无占位/假实现/未来函数/隔离违规，密钥扫描无命中，受保护脏文件未动。

主Agent续跑补齐审计未完成项：冻结manifest独立重算47/47一致（evaluator自身
按_normalized_sha256规范化EXPECTED_MANIFEST_SHA256为零后哈希，与manifest记录
92fb629b…一致；原始文件哈希不同属设计防循环），manifest SHA
f5e8a4e79eeb9668dad1dba964a68b924ebd50402dfccbd163c0ef1d95d6c787，
_drift()实测{}；定向测试 round14+round13 共30 passed in 30.65s（主Agent实跑）。
全量505 passed为开发方结果（494.98s），本轮审计未独立复跑全量，如实标注。

新遗留 P2-8（候选，非P0/P1）：预检与mkdir/open间TOCTOU窗口（lock检查后被换
符号链接时os.open未带O_NOFOLLOW会跟随；anchor被换指向目录的符号链接时
mkdir exist_ok可穿过）。竞态下结构化返回仍成立（OSError收敛，Mock验证）；
攻击者需anchor父目录写权限，同uid威胁模型下本可直接替换anchor，属既有
TOCTOU类、非本轮引入。真实竞态时序、真实EACCES（root环境）、设备节点、
Windows/WSL2/VM/断电：NOT VERIFIED。

结论：P2-7 审计 PASS（新P2-8候选）。holdout 0/13（2026-12-30 00:41 CST实跑
fetch_holdout，12-29美股盘中132根未完整被正确拒绝，未查看表现）、滑点n=0、
P8 BLOCKED_HUMAN 0/100、NOT DEPLOYABLE。
