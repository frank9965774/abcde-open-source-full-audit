# NVDA Adaptive KDJ 第29轮开发报告（2026-12-30，开发方，待独立审计，不自称 PASS）

基线：HEAD `dd82568`（第28轮独立审计 PASS，691 tests，
冻结 manifest
`71e36ad4e333aacd0a17f8dc7776a1d97f8020b70934c3d35610dce38ba21dc2`），
holdout 1/13，滑点 n=0，P8 BLOCKED_HUMAN 0/100，
NOT DEPLOYABLE。三脏文件
（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 已修改、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md` 未跟踪、
`docs/label_replacement_record.md` 未跟踪）原样未碰、未提交。
隔离：只改本项目；不碰 V2/四版本/formal executor/supervisor/
systemd/正式 DB，不连券商、不下单、不真钱、不付费。

## 本轮任务：第28轮审计新 P3（固定路径 by-name 写入未披露）

第28轮审计新 P3（预存、披露完整性）：固定路径按名写入面
未逐项披露——p8 `write_outputs`（pack/manifest/template
write_text + pack_path.read_bytes）、fetch_yahoo
DATA_MANIFEST write_text、fetch_yahoo_extra write_text、
各实验结果 JSON write_text、p8_label_html OUT.write_text：
植入 FIFO 可挂死、symlink 可覆写目标、硬链接可截断受害
文件。触发需同 UID 写仓库/输出目录，不泄漏 holdout、
不计数、不推进 >=13 门。本轮优先真实修复而非只披露。

### 修复前复现（临时目录合成探针，带 timeout，未看真实 holdout 表现）

- p8 `write_outputs` 输出目录植入 symlink
  `p8_label_pack.json -> victim.txt`：victim 被覆写为 pack
  JSON（原 `VICTIM-ORIGINAL` 消失）。
- 植入硬链接 `p8_label_pack_manifest.json`（与 victim 同
  inode）：victim 被截断覆写为 manifest JSON。
- 实验结果式悬空 symlink `result.json -> created.txt`
  write_text：目标文件被创建并写入。
- 植入 FIFO `p8_label_pack.json`，`timeout 3` 调用
  `write_outputs`：exit 124 超时挂死复现。

### 修复（真实编码）

1. `validation/holdout_guard.py` 新增共享 safe-write：
   `safe_write_regular_file(path, data)` /
   `safe_write_text_file(path, text)`（UTF-8）。既存名必须
   lstat 为单链接普通文件，否则打开前结构化 ValueError
   拒绝；新名 `O_CREAT|O_EXCL` 创建；打开
   `O_WRONLY|O_NOFOLLOW|O_NONBLOCK`（不挂死不跟随）；
   ftruncate 前 fstat 校验普通文件 + `st_nlink==1` +
   与目录项 (dev, ino) 身份一致（lstat-open 间换成
   symlink/FIFO/硬链接均拒绝、受害字节不变）；写后目录项
   仍指向同一 inode。正常新建/单链接覆写字节与
   write_bytes 一致。
2. 三处具名写入全修：p8 `write_outputs` 三输出改
   safe-write，`pack_sha256` 改为对实际写入字节哈希
   （去掉 by-name `pack_path.read_bytes()`）；
   fetch_yahoo `DATA_MANIFEST.json` 改 safe-write；
   实验结果 JSON 改 safe-write（见下）。
3. 同类固定路径写入一并修（全仓 grep
   write_text/write_bytes/open(...,'w'/'a') 分类后）：
   fetch_yahoo_extra 日 CSV（exists 改 lexists 语义跳过
   悬空 symlink 植入 + safe-write）与 DATA_MANIFEST、
   p8_label_html OUT、p4_multiday_oos / oos_ablation /
   signal_quality / low_reversal / kdj_macd_momentum /
   signal_purification / sigpurify_p1_fixes /
   unified_signal_groups 结果 JSON、freeze_manifest
   FROZEN_SHA256.json（SHA 改对写入字节哈希，去掉
   read_bytes 回读）、slippage_calibration 与
   holdout_integrity 的 `--out`（默认/受限固定路径，
   一并 safe-write）。validation 内非测试 write_text/
   write_bytes 已清零（仅注释/docstring 提及）。
4. `fetch_holdout._write_tmp_no_follow` docstring 补披露
   第28轮审计点名的子情形：陈旧单链接普通 tmp 在
   lstat-open 间被换成另一单链接普通文件仍会截断该文件
   （同 UID ABA 类）。

### 残余披露（逐项，未修类及理由）

- 状态/配置固定路径（已披露类，operator 控制的数据
  home，非仓库输出面）：autonomous_engine
  PersistentState tmp write_text+replace、deployment/
  identity tmp write_text+replace、monitoring/soak
  tmp open('w')+replace、run_autonomous legacy
  copyfile 到固定 tmp、autonomous_engine scheduler
  lock open('a+')、coding_agent 日志 append、
  deployment/reliability open('a+')。tmp 名植入
  symlink/FIFO 仍可跟随/挂死，触发需同 UID 写数据
  home；本轮未修（跨 deployment/monitoring 引入
  validation 依赖会扩大冻结闭包），逐项披露于此。
- deployment/backup `_restore_data_swap` staging
  `target.write_bytes`：全新 TemporaryDirectory 内、
  arc 名 is_relative_to 校验；植入需同 UID 竞态写
  新鲜临时目录。backup `shutil.move` 同类。披露。
- scripts/operational_e2e `--out`/env 操作者显式路径
  （默认 mkstemp 新鲜文件）：operator-named 类，披露。
- safe-write 自身残留：lstat-open 间换成另一单链接
  普通文件会截断该文件（同 UID ABA）；父目录 symlink
  重定向属操作者路径选择；同 UID 原地改写不防。
  真实环境时序 NOT VERIFIED。
- 既有残留不变：操作者显式读路径、backup/logrotate
  扫描后按名读竞态、evaluator 未钉住 claim/result
  按名读、仓库自读、同 UID ABA/原地改写。

### 测试

新增 `validation/test_security_round29.py` 15 测试：
safe-write 新建/覆写字节、symlink/悬空 symlink/硬链接/
FIFO/目录结构化拒绝且受害不变（FIFO 带线程超时断言
不挂死）、write_outputs 正常字节+SHA 一致、三输出名
x symlink/hardlink/FIFO 九组合拒绝受害不变。
针对性：round29 + tests/test_p8_label_pack 共 26 passed。
全量 `.venv/bin/python -m pytest tests validation -q`：
707 passed（649.44s，exit 0，基线 691+15；首跑 706 passed+1 failed 为 REGISTRY/matrix SHA 未同步的一致性测试，同步后定向 17 passed 并全量复跑通过；中途一次复跑因服务重启 SIGTERM 中断于约 58%，未计入）。

### 冻结 manifest

改动含冻结文件（holdout_guard/fetch_yahoo_1m/
fetch_holdout/freeze_manifest/各实验模块等），按既有
流程 refreeze：47 文件，freeze_round
`round29_fixed_path_safe_write_p3`，manifest SHA256
`dd782cb96567d885f33012342ff7cc0b973fe63eb9fd11bd403e5edc02eea089`
（取代 71e36ad4；evaluator EXPECTED_MANIFEST_SHA256
常量同步，复跑 freeze SHA 不变，`_drift()` = {}，
文件 SHA/常量/manifest 三方一致；REGISTRY/matrix
SHA 同步）。

### 只读状态核对

- holdout：authoritative 目录 DATA_MANIFEST 只读计数
  holdout_days_accumulated=1（1/13），today_et=20261230，
  written_new_days=[]，evaluation_status=
  NOT_EVALUATED_ACCUMULATION_ONLY。未看表现、未调参。
- 滑点：REAL n=0、PAPER_DEMO n=0，双池
  INSUFFICIENT_DATA，不称校准。
- P8：BLOCKED_HUMAN，模板 100 行 human_label 全空
  （labeled=0），manifest status=BLOCKED_HUMAN
  sample_count=100。
- 真实环境五项：NOT VERIFIED，未执行。
- 密钥/隔离扫描：改动 diff 无 token/secret/password/
  api_key/longbridge/broker/systemd/formal 命中；
  只改本项目 validation/ 与文档。

结论：NOT DEPLOYABLE。awaiting independent audit，
不自称 PASS。
