# NVDA Adaptive KDJ Round30 独立审计报告（2026-12-30）

结论：**PASS（round30 范围），无 P0/P1/P2，NOT DEPLOYABLE 不升级。**
开发 commit `4cf766f`，基线 `8824798`。

审计执行说明：独立审计子 Agent 完成代码审查与隔离 worktree 全量复跑
（754 passed，671.26s，exit 0）后工具被安全拒绝、探针未跑；主 Agent
补齐自写探针、manifest 独立重算与状态只读核对后下结论。队列/状态/
日报审计条目因并发 P8 P2 修复正改动同三文件，本轮 defer（report-only
提交），下轮补记，不得视为已同步。

## 实测证据

- 修复前复现（隔离 worktree @8824798，timeout 10 合成探针）：
  `state.tmp` 植入 symlink→victim，`PersistentState.save()` 后
  victim 被覆写（FAIL）、`state.json` 本身变成 symlink（FAIL），
  与开发报告复现一致。
- 修复后同探针 @4cf766f：**12/12 OK**——tmp symlink victim 不变、
  state 为普通文件、state 本身 symlink 被目录项替换 victim 不变、
  FIFO tmp 不挂死保存成功；`safe_append_text`/`open_lock_file_no_follow`/
  `safe_write_bytes_in_place`/`write_new_file_exclusive` 对 symlink
  植入结构化拒绝 victim 不变，append 硬链接/FIFO 拒绝不挂死，
  正常 append 字节正确。
- 全量独立复跑：隔离 worktree @4cf766f，
  `.venv/bin/python -m pytest tests validation -q` → 754 passed，
  671.26s，exit 0（基线 715 + round30 新增 39）。
- Manifest 独立重算：48 entries，文件 SHA256
  `6c7f08f699b9c3a55cef99d12c5241473e6c4b2cac80fb4d3bdc124ee40ba96f`，
  `_drift()={}`；REGISTRY/矩阵/evaluator 常量同步该 SHA。
- 密钥/隔离扫描 diff：仅报告自身扫描句与既有 FORBIDDEN 常量命中，
  无凭证、无券商/V2 接线。
- 状态只读核对：holdout 数据家仅 `nvda_20261229_1m.csv` +
  DATA_MANIFEST，**1/13**，未看表现未调参；滑点 REAL/PAPER_DEMO
  n=0 `INSUFFICIENT_DATA`；P8 `validate-labels` 实跑
  BLOCKED_HUMAN 0/100，anchor_mismatch=false；真实环境五项
  NOT VERIFIED 未执行。

## 残留（P3，非阻断，下轮顺手）

- `create_backup` dest 先 `resolve()`：预植入 dangling symlink 解析到
  目标路径再 exclusive 创建，不覆写既存字节，但与“一律拒绝”表述
  需区分披露。
- atomic 新文件 mode 固定 0o644 覆盖 umask，严格 umask 下比原
  write_text 更宽松（已在 safe_io docstring 披露取舍）。
- 父目录 symlink、同 UID ABA/原地改写、读侧按名残留、atomic
  replace 不 fsync 目录：开发已披露，披露属实，未根治不声称修复。
- 并发审计 `8824798` 新 P2（P8 quality gate fail-open）不在本轮
  范围，未被本轮掩盖，仍为下一轮最高优先级（并发修复进行中）。

## 判定

- CODE_SECURITY：PASS（round30 范围）
- STRATEGY_VALIDATION：PARTIAL，有效性 NOT VERIFIED
  （holdout 1/13、滑点 n=0、P8 0/100）
- REAL_ENVIRONMENT：NOT VERIFIED（五项未执行）
- DEPLOYMENT：FAIL / NOT DEPLOYABLE
