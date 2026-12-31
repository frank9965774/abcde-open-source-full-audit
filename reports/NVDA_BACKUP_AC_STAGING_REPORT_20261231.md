# A+C 异机备份 staging 准备报告（2026-12-31）

- 依据：frank 2026-12-31 12:32 确认 A（新建 GitHub Private 仓）+ C（本地加密）；
  密钥 frank 本人保管，不交 Muse、不写入代码/日志/报告。
- 范围：**仅 staging 准备**。未创建私有仓、未上传任何账本、未改生产备份、
  未生成/未使用 frank 正式密钥。演练用一次性测试口令在 /tmp 生成、用后销毁。
- 结论：**备份整体 NOT PASS**——staging 演练通过，但私有仓未建、密文未异机上传、
  正式口令未设、真异机恢复未做，生产异机备份尚未生效，不得冒充已备份。

## 备份集清单（最小集，12 文件）
- 账本：`NVDA_V2_UNIFIED/V2U/db.sqlite`（一致性快照，见下）
- 状态/配置：`runner_state.json`、`V2U/config.json`
- 日志：`runner.log`、`autorecover.log`、`V2U/runtime.log`
- 代码/单元：`runner.py`、`fast_engine.py`、`launch/autorecover.sh`、
  `launch/restore_v2u_systemd.sh`、两个 `.service` 单元源文件
- 排除：heartbeat、锁文件、__pycache__（易失可重建）
- 单份密文实测约 1.66MB；保留 30 份约 50MB。

## SQLite 一致性设计
- 活库 journal_mode=delete、无 WAL 文件。staging 演练用 copy-verify 模式：
  先复制活库文件（不加锁，不影响运行中 runner），再从副本用 sqlite3 backup API
  生成快照并 integrity_check + foreign_key_check；副本被写撕裂时校验失败自动重试
  （最多 5 次），绝不带病打包。实测第 1 次即 integrity=ok。
- 生产可选 online 模式（只读连接 + backup API 分片复制）：官方一致性保证，
  但 delete 模式下短暂持读锁、写者需等待 busy_timeout。模式选择待生产批准时定。
- 明文暂存与上传目录物理分离（/tmp 独立目录），finally 必销毁；
  演练中发现并修复一处真 bug：初版暂存目录位于上传目录内且扫描在销毁前执行，
  已改为分离 + 必销毁，复测通过。

## 加密与上传门
- gpg 对称加密 AES256、S2K 迭代 65011712；口令只经交互输入或演练口令文件，
  不进 argv/env/日志/报告。正式口令由 frank 保管，丢失=密文作废。
- 上传集白名单：只允许 `*.tar.gz.gpg` + `*.sha256` + 极简 `BACKUP_MANIFEST.json`
  （仅快照 id/时间/密文哈希/大小，无账本内容）。明文账本、runner_state、.env、
  私钥、Token 模式、.partial 中断残留一律拦截（退出码 2），扫描只报类别不报内容。
- 中断保护：密文先写 `.partial`，加密完整+SHA256 后才原子改名；残留 `.partial`
  被扫描门拦截，永不上传。重复保护：同内容哈希已存在则跳过、绝不覆盖。

## 演练结果（/tmp 隔离，11 项全过，演练目录与一次性口令已销毁并核实不存在）
| # | 测试 | 结果 |
|---|---|---|
| T1 | 真实账本 copy-verify 快照+加密+扫描门 | PASS（12 文件，integrity=ok，attempts=1，密文 1659251 字节） |
| T2 | 隔离目录恢复+账本一致性 | PASS（SHA256/解密/MANIFEST 逐文件哈希/integrity/FK/12 表行数与清单一致/runner_state JSON 可解析） |
| T3 | 密文翻转字节 | PASS（SHA256 拦截，rc=2） |
| T4 | 损坏密文+伪造 sha 文件 | PASS（gpg 完整性拦截，rc=3） |
| T5 | 错误口令 | PASS（解密失败，rc=3） |
| T6 | 截断密文（中断上传模拟） | PASS（解密失败，rc=3） |
| T7 | 明文扫描：假 Token/db.sqlite/.env/.partial | PASS（4 文件全拦截，rc=2） |
| T8 | 密文目录扫描 | PASS（放行） |
| T9 | 合成数据重复快照 | PASS（第二次 DEDUP_SKIP，rc=3，不覆盖） |
| T10 | 中断 .partial 残留 | PASS（扫描拦截，rc=2） |
| T11 | 恢复到非空目录 | PASS（拒绝覆盖，rc=4） |

## 六项验收逐项状态
1. SQLite 一致性备份设计与本地演练：**staging PASS**（copy-verify 实测；online 模式未实测）
2. 备份集清单（runner_state/配置/日志/账本/代码/单元）：**staging PASS**
3. 本地加密流程：**staging PASS**（一次性口令）；正式口令未设、frank 保管方式待确认
4. 明文扫描上传拦截 + SHA256 校验：**staging PASS**（T3/T7/T8/T10）
5. 中断/重复/损坏/恢复失败测试：**staging PASS**（T3–T6、T9–T11）
6. 异机恢复流程与隔离恢复演练：**staging PASS**（T2 + RESTORE_RUNBOOK.md）；
   真异机恢复（私有仓下载→另一台机器）**未做**
- 整体：**NOT PASS**。未全过生产验收：私有仓未创建、密文未上传、正式口令未设、
  定期备份未启用、真异机恢复未验证。以上完成并复测前，不得宣称异机备份生效。

## 待 frank 确认（下一步）
1. 私有仓仓名（建议 `nvda-private-backup`）与创建授权（账户操作）。
2. 正式口令保管方式（密码管理器/离线双份）；口令由 frank 本人设定与输入。
3. 备份频率与保留份数（建议每交易日收盘后 1 次、保留 30 份）。
4. 确认后执行：建仓→回读核实 private=true→首次密文上传→回下载核 SHA256→
   隔离恢复演练→才算 A+C 通道打通。

## 交付物（workspace/NVDA_BACKUP_AC_STAGING_20261231/）
- `backup_staging.py` / `restore_staging.py` / `scan_plaintext.py`（staging 草案，未接生产）
- `CREATE_PRIVATE_REPO_CHECKLIST.md` + `create_private_repo.draft.py`
  （默认 dry-run 不发请求；--execute 无 frank 确认环境变量时拒绝，实测 rc=2）
- `RESTORE_RUNBOOK.md`（异机恢复流程：隔离校验→券商对账→才可启动）
- 本报告无账本明文、无订单号、无资金数字、无任何密钥/Token。
