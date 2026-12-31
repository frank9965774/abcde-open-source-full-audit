# A+C 异机备份下一阶段计划（2026-12-31）

- 依据：frank 2026-12-31 已确认 A（GitHub Private 仓）+ C（本地加密），方案不再重问；
  背景报告 `~/workspace/NVDA_BACKUP_AC_STAGING_REPORT_20261231.md`。
- 本轮范围：**只做准备与计划**。未创建仓库、未改任何账户权限、未上传 GitHub、
  未生成/未索要正式口令、未接生产定时任务、未改生产备份配置、未动生产。
- 当前结论：**备份整体 NOT PASS**。staging 11 项演练全过 ≠ 异机备份生效；
  私有仓未建（本轮未用任何凭证核查，状态记为待 frank 创建/确认）、密文未上传、
  正式口令未设、真异机恢复未做。以下六项验收 A–F 全部完成并复测前，
  不得宣称备份 PASS。

## 1) staging 证据核查（2026-12-31 本轮只读复核）

交付目录 `~/workspace/NVDA_BACKUP_AC_STAGING_20261231/` 仍在，文件齐全
（修改时间均为 2026-12-31 12:33–12:34 北京时间）：

| 文件 | 大小 | 用途 | 复核结果 |
|---|---|---|---|
| `backup_staging.py` | 9375 B | 一致性快照→打包→gpg AES256 加密→扫描门 | 语法解析 OK |
| `restore_staging.py` | 4229 B | SHA256→解密→隔离恢复→逐文件/账本校验 | 语法解析 OK |
| `scan_plaintext.py` | 3079 B | 上传白名单+明文/凭证模式拦截 | 语法解析 OK |
| `create_private_repo.draft.py` | 2468 B | 建仓草案（默认 dry-run，`--execute` 需 frank 确认） | 本轮未运行 |
| `CREATE_PRIVATE_REPO_CHECKLIST.md` | 2287 B | 建仓清单 | 在 |
| `RESTORE_RUNBOOK.md` | 2147 B | 异机恢复流程 | 在 |

演练证据（背景报告记录，演练目录与一次性测试口令已销毁）：T1–T11 全过——
SQLite copy-verify 一致性快照（integrity=ok、attempts=1、密文 1659251 字节）、
隔离恢复 12 表行数一致、密文翻转/损坏/错口令/截断均被拦截、明文扫描拦截
假 Token/db.sqlite/.env/.partial、重复快照 DEDUP_SKIP 不覆盖、中断 .partial
拦截、恢复到非空目录拒绝。

### 脚本可复用性与上传前必须处理的问题

可直接复用：

- `backup_staging.py`：12 文件最小备份集、copy-verify 快照（不锁活库、撕裂重试
  最多 5 次、integrity_check + foreign_key_check）、明文暂存与上传目录物理分离
  且 finally 必销毁、gpg 对称 AES256 + S2K 迭代 65011712、正式口令走交互
  getpass 经管道 fd 传给 gpg（不进 argv/env/日志/落盘）、.partial 原子改名、
  重复内容跳过不覆盖、输出目录自动过扫描门。
- `restore_staging.py`：要求密文旁有 `.sha256` 才恢复；SHA256→解密→路径穿越
  拦截→MANIFEST 逐文件 SHA256→integrity_check/foreign_key_check→表行数对清单→
  runner_state.json 可解析；非空目标目录拒绝（rc=4）。
- `scan_plaintext.py`：白名单只放行 `*.tar.gz.gpg` + `*.sha256` +
  `BACKUP_MANIFEST.json`；明文账本/.env/私钥/.partial/SQLite 魔数/Token 模式
  一律拦截（rc=2），只报类别不报内容。

上传前必须先改（staging 脚本改动 + 复测，不属本轮范围，未执行）：

1. **外部 Manifest 超出最小集**：现 `BACKUP_MANIFEST.json` 除快照 id/时间/密文
   文件名/密文 SHA256/大小外，还含 `content_hash`、`tar_sha256_inside`、
   `file_count`，且 snapshot_id 内嵌 content_hash 前 12 位。按"只允许不含账本
   内容的最小 Manifest"约束，首次上传前应删去这三字段、snapshot_id 改为
   时间+随机串，并重跑扫描/去重/恢复相关演练。去重逻辑若依赖 content_hash，
   改为仅本地比对、不写外部清单。
2. **online 快照模式未实测**：生产首次备份继续用已实测的 copy-verify；
   online 模式（只读连接+backup API，delete 日志模式下短暂持读锁）未经演练，
   不得直接用于首次正式备份。
3. **无上传/保留清理/告警代码**：现脚本只生成密文三件套。上传动作、保留 30 份
   清理、失败告警均未实现，属第 3 节启用计划，须 frank 授权后另行实现与演练。
4. `--passphrase-file` 仅限演练一次性口令；正式备份/恢复一律交互输入，
   禁止用该参数传正式口令。

## 2) frank 操作清单

### 2.1 建 Private 仓（frank 本人操作，Muse 不代建、不改账户权限）

1. 登录 GitHub → New repository → 仓名 `nvda-private-backup` →
   可见性选 **Private**（建仓页默认 Public，必须手动改，提交前再确认一次）→
   不勾选公开模板/示例内容 → Create。
2. 建仓后自查：仓名旁显示 Private 标记；Settings → Collaborators 为空
   （不加任何协作者）；账号已开启 2FA（未开先开）。
3. 把"已建仓、仓名、private 已确认"告诉 Muse 即可；**不要**把任何 Token、
   密码发到聊天。后续上传前，执行方必须先回读核实 `private=true /
   visibility=private`，核实不通过立即停止、绝不上传。

### 2.2 授权最小权限（frank 本人设置）

- 推荐：GitHub Fine-grained personal access token，Repository access 只选
  `nvda-private-backup` 一个仓，权限只给 Contents: Read and write，
  设有效期（如 90 天，到期 frank 本人续）。
- Token 只存入 Muse 安全凭证存储/连接器通道，不进聊天、不进代码、不进日志、
  不进任何仓库。禁止使用全账户权限的 classic token 做备份上传。
- 备选：frank 本人手动上传密文三件套（零授权），但定期备份无法自动化；
  二选一由 frank 定。

### 2.3 正式口令设置与保管（只能 frank 本人）

1. 在密码管理器内生成随机口令（建议 20 位以上），存入密码管理器；
   再做一份离线备份（纸质密封/离线介质），与密码管理器分开存放。双份都丢 =
   全部密文作废，无任何找回途径（gpg 对称加密无后门）。
2. 口令绝不提供给 Claude，绝不写入代码/日志/报告/任何仓库，绝不截图发送。
   备份/恢复时只由 frank 在交互提示下当场输入（不回显、不落盘）。
3. 轮换规则（如需换口令）：新快照用新口令加密；旧口令须保留到旧密文全部
   过保留期删除为止，否则旧备份不可恢复。

### 2.4 首次加密上传流程（命令模板，不含口令；frank 在场输入口令）

```bash
# 0. 前置：私有仓已建且 private 已确认（2.1）；外部 Manifest 最小化改动已完成并复测（第 1 节问题 1）
# 1. 生成密文（交互输入正式口令两次确认；输出目录用独立空目录）
mkdir -p /tmp/nvda-backup-out
python3 ~/workspace/NVDA_BACKUP_AC_STAGING_20261231/backup_staging.py \
  --outdir /tmp/nvda-backup-out --sqlite-mode copy-verify
# 期望输出：SNAPSHOT_OK ... / DB integrity=ok ... / SCAN_RESULT=PASS
# 任一 BLOCKED / 非 0 退出码：停止，不上传，先查因

# 2. 上传前独立复核：目录里只能有三件套
ls -l /tmp/nvda-backup-out
python3 ~/workspace/NVDA_BACKUP_AC_STAGING_20261231/scan_plaintext.py /tmp/nvda-backup-out
cd /tmp/nvda-backup-out && sha256sum -c *.sha256
```

3. 上传：只上传 `*.tar.gz.gpg` + `*.sha256` + `BACKUP_MANIFEST.json` 三件套
   到私有仓（frank 手动上传，或 frank 授权后由 Muse 用 2.2 的最小权限
   Token 上传）。禁止上传：明文账本/资金/持仓/订单、runner_state、.env、
   凭证/Token/私钥、.partial 残留——扫描门拦截之外，上传前人工再看一遍文件列表。
4. 上传后回下载到**另一目录**（真异机验收时为另一台机器，见 2.5），
   核对下载文件 SHA256 与本地 `.sha256` 一致；不一致则该快照作废、查因重传。
5. 记录首次备份结果（快照 id、密文大小、SHA256 前缀、上传/回下载校验结果），
   不记录口令与任何账本内容。

### 2.5 异机恢复验收（真异机，未做前不得宣称 PASS）

在**另一台机器**（非本机、非本机目录模拟）上执行，frank 当场输入口令：

```bash
# 下载目标快照三件套到异机后：
sha256sum -c nvda-backup-<id>.tar.gz.gpg.sha256
python3 restore_staging.py \
  --cipher nvda-backup-<id>.tar.gz.gpg \
  --target /tmp/nvda-restore-check    # 必须不存在或为空
```

验收逐项（全部满足才算该项过）：

- 哈希：下载密文 SHA256 与 `.sha256` 及外部 Manifest 中 cipher_sha256 一致
  （输出 `SHA256_OK`）。
- 解密：frank 输入正式口令解密成功（`DECRYPT_OK`）；错口令明确失败已由
  staging T5 证明，异机不需再试错口令。
- 逐文件校验：MANIFEST 逐文件 SHA256 全一致（`MANIFEST_OK files=12`）。
- SQLite：`PRAGMA integrity_check` = ok、`PRAGMA foreign_key_check` 无违规、
  12 表行数与备份时清单一致（`LEDGER_OK ... counts_match_manifest=true`）。
- 状态文件：runner_state.json 可解析（`RUNNER_STATE_JSON_OK`），最终 `RESTORE_OK`。
- 恢复后纪律：只恢复到隔离目录校验，绝不直接覆盖生产路径；真要启用恢复的
  状态前，必须先与 Longbridge Paper 账户实际持仓/订单对账（以券商为准），
  对账通过才可装单元启动（见 `RESTORE_RUNBOOK.md`）；校验完销毁异机明文副本。

## 3) 定期备份启用计划（待 frank 授权，未授权不接生产定时、不改生产配置）

| 项 | 计划 |
|---|---|
| 频率 | 每交易日收盘后 1 次（建议美东 16:30 后、账本当日收盘状态稳定时；注意夏令时，排程以美东时间为准换算） |
| 保留 | 最近 30 份（单份密文约 1.66MB，30 份约 50MB）；只在新快照上传+回下载哈希校验通过后才清理最旧一份，永不删最后一份已验证备份 |
| 失败告警 | 任一步失败（快照 integrity 非 ok、扫描 BLOCKED、上传失败、回下载哈希不一致、连续 2 个交易日无新备份）当日告警 frank，不静默跳过；告警只报阶段与错误类别，不带账本内容 |
| 恢复演练 | 每月 1 次隔离目录恢复校验（哈希/解密/integrity/FK/逐文件）；每季度 1 次真异机恢复演练；演练结果记录日期与结论 |
| 启用前置 | 六项验收 A–F 中 A–E 先过；上传/清理/告警代码实现后先 staging 演练（含失败注入）再接定时 |

两个必须 frank 拍板的设计点（计划阶段先列明，不擅自决定）：

1. **无人值守与口令保管的冲突**：正式口令只能 frank 保管、交互输入，
   因此"全自动定时加密"在现约束下做不到。可选：(a) 定时只提醒+备好命令，
   frank 每交易日收盘后手动触发并输入口令（推荐起步，零口令暴露）；
   (b) frank 另行批准口令进入受控密钥存储的设计（需单独安全评审，
   口令仍不进代码/日志/聊天/公开仓）。未拍板前不接自动定时加密。
2. **保留清理与 Git 历史**：密文文件直接提交进 git 仓时，删除旧文件后
   历史 blob 仍在仓内（密文无明文风险，但仓体积按每交易日约 1.66MB
   持续增长，年增约 400MB 级）。可选：(a) 每份快照作 Release 资产上传，
   过期资产可真删除；(b) 接受历史增长，定期由 frank 决定是否重建仓。
   首次上传前定，避免事后迁移。

## 4) 当前状态对照六项验收 A–F

| 项 | 验收内容 | 状态 |
|---|---|---|
| A | Private 仓 `nvda-private-backup` 已建且回读核实 private=true | **未过**（未建；本轮未用凭证核查，待 frank 创建/确认） |
| B | 正式口令已由 frank 设置并双份保管，交互输入可用 | **未过**（未设；演练一次性口令已销毁） |
| C | 首次密文三件套上传私有仓，扫描门 PASS、无明文/凭证 | **未过**（未上传；且外部 Manifest 最小化改动待做，见第 1 节问题 1） |
| D | 回下载密文 SHA256 与本地/Manifest 一致 | **未过**（未上传，无从回下载） |
| E | 真异机下载→哈希→解密→integrity_check/foreign_key_check/逐文件/12 表校验全过 | **未过**（仅本机隔离演练 T2 过，真异机未做） |
| F | 定期备份（每交易日收盘后、保留 30、失败告警、恢复演练周期）已授权启用 | **未过**（仅本计划，未授权、未接定时、未改生产配置） |

已过的仅为 staging 层：11 项演练全过（一致性快照、AES256 加密、明文扫描
拦截、SHA256、损坏/错口令/截断/重复/中断、隔离恢复 12 表一致）。
**整体：NOT PASS。** A–F 全过并复测前，不得宣称异机备份生效。

## 待 frank 事项（按顺序）

1. 本人创建 Private 仓 `nvda-private-backup` 并确认 private（2.1），
   回告 Muse 已建（不发 Token/密码）。
2. 本人设置正式口令并双份保管（2.3）；口令不交 Muse。
3. 决定上传授权方式：最小权限 Fine-grained Token（只限该仓 Contents 读写）
   存入安全凭证存储，或本人手动上传（2.2）。
4. 决定定期备份两个设计点：手动触发输入口令 vs 另行评审密钥存储；
   Release 资产 vs git 文件提交（第 3 节）。
5. 以上就绪后授权执行：Manifest 最小化改动+复测 → 首次加密上传（frank 在场
   输入口令）→ 回下载哈希 → 真异机恢复验收 → 再授权定期备份启用。
