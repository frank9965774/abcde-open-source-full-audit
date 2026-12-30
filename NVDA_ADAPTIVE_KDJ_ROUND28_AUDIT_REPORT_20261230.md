# NVDA Adaptive KDJ 第28轮独立审计报告（2026-12-30）

结论：**PASS（第28轮范围）**。无 P0/P1/P2。第27轮续作审计
（2b3a7c8）新 P3（holdout_guard 内容哈希按名 read_text 植入
FIFO 无限阻塞 guarded 入口）**CLOSED**，同类修复面抽查均
成立。发现新 P3 一项（fail-closed 为主、预存、非本轮引入，
披露完整性问题，见下）。NOT DEPLOYABLE。

审计对象：开发 commit `70f2040`，基线 `2b3a7c8`（manifest
55440453…）。隔离：只读审计 + 本报告；不改生产代码；不碰
V2/四版本/formal executor/supervisor/systemd/正式 DB；不连
券商、不下单、不真钱、不付费。三脏文件
（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 已修改、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md` 未跟踪、
`docs/label_replacement_record.md` 未跟踪）未碰、未提交、
不在 2b3a7c8..70f2040 diff 内（28 文件）。探针在临时目录
合成数据，未看真实 holdout 策略表现、未调参、未评估
E1-E25；holdout 只读核对计数 1/13。

## diff 全审

`validation/holdout_guard.py` 新增
`safe_read_regular_file(path, require_single_link=True)`：
lstat 普通文件检查（symlink/FIFO/目录/设备/socket 不打开
即结构化拒绝）、`O_RDONLY|O_NOFOLLOW|O_NONBLOCK` 打开、
fstat 打开 inode 普通 + `st_nlink==1`（可关）+ 目录项
(dev, ino) 身份一致、读后目录项仍指向同一 inode 且
st_nlink==1；`_holdout_content_hashes` 改走安全单次读取，
缓存键加入 (st_dev, st_ino)，缓存 >4096 条清空。同类修复：
fetch 先前 manifest 安全读 + 三处 tmp 写入
`_write_tmp_no_follow`（非普通/symlink/硬链接 tmp 只删名
重建 O_EXCL，陈旧单链接普通 tmp fstat 证明后截断）、
multiday.load_day、实验 provenance glob 哈希五处、
p4_p10 隔离扫描（非普通记 loud hit）、fetch_yahoo
quality/cross_source 安全读 + write_days lexists +
O_EXCL|O_NOFOLLOW、slippage load_jsonl + main 输入哈希
同字节、evaluator by-name E23 安全单次读 + 哈希取自解析
同字节、p8 源/pack/labels 读取。+10 测试
`validation/test_security_round28.py`。无占位/假实现、
无未来函数、无 V2/formal 接线；diff 密钥/隔离扫描
（api_key/secret/password/token/longbridge/lb_papertrading/
place_order）无命中，仅报告正文与 p4_p10 forbidden 关键词
表本身、冻结清单中的 systemd 单元文件名。

## 修复前复现（临时 worktree @2b3a7c8，timeout 5）

- guard 内容哈希：FIFO 规范日名 exit 124 挂死复现；
  normal 计入 1、symlink 跟随计入 1、硬链接计入 1、
  目录 0、BOM 1。
- 同类面 FIFO 均 exit 124 挂死：multiday.load_day、
  evaluator by-name `_e23_records`、fetch 先前
  DATA_MANIFEST.json 读取。
- fetch_yahoo write_days 悬空 symlink：被跟随、目标文件
  被创建（written=['20261229']，绕过 never-overwrite）。
- tmp write_text 跟随 symlink 覆写 victim（旧模式复现）。

## 修复后自写探针（57 项，56 如预期，1 探针预期错误）

临时目录合成探针，FIFO 类带线程 timeout 防挂死：

- safe_read 本体 15 项：normal 字节+identity 精确、FIFO/
  目录/symlink/悬空 symlink/硬链接（默认）/缺失/
  /dev/null/Unix socket 结构化拒绝且不挂死、硬链接
  allow 模式读字节、空文件 OK、or_raise FIFO 抛
  ValueError；竞态三项（读中换名替换、读中新增硬链接、
  lstat-open 间换名）均因 inode 身份/st_nlink 检查拒绝。
- guard 哈希面 14 项：normal 哈希与独立重算逐字节一致、
  FIFO 空集立即返回且 guarded 入口正常推进、symlink/
  硬链接/目录排除、BOM 仍入哈希集（严于计数面属实）、
  无效 UTF-8 排除不抛、cutoff 日不哈希、两真实日两哈希、
  缓存同尺寸同 mtime 换 inode 重读新哈希、换标签内容
  仍被 content hash 拒绝；残留复现 1 项：同 inode 原地
  改写并恢复 size/mtime_ns 仍服务旧哈希——与开发披露
  一致（同 UID 前提）。
- fetch tmp/manifest 10 项：tmp FIFO/symlink/硬链接/
  陈旧/悬空 symlink 植入均安全落盘且 victim/目标不变、
  st_nlink==1，目录植入 fail-loud 不挂死；先前 manifest
  FIFO/symlink/目录/硬链接植入 main 均正常完成
  （accumulated=0、新 manifest 为真实文件、victim 不变）。
- 同类面 17 项：load_day/load_jsonl FIFO+symlink 拒绝、
  evaluator by-name E23 FIFO/symlink/硬链接/目录拒绝且
  正常空文件 SHA 为同字节哈希、fetch_yahoo 悬空 symlink
  跳过不建目标 + FIFO 既存跳过 + quality FIFO/symlink
  拒绝、provenance 安全读 FIFO fail-loud、p8
  load_source_csv FIFO/symlink 拒绝；p4_p10 隔离扫描在
  隔离 worktree 植入 FIFO `*.py` 记 loud hit、verdict
  FAIL、不挂死（1 项）。
- 1 项探针预期错误（非代码缺陷）：load_day 硬链接预期
  "允许读字节"，探针以单行 fixture 断言返回非空，实际
  读成功后因 time_key/time_et 不符抛 ValueError，与
  normal 单链接同一错误——硬链接 allow 行为本身成立，
  已单独核实错误信息区分。

## 残留披露核查

开发披露残留逐项核对属实：操作者显式路径
（market_data/bars.load_history_csv 等）、状态/配置固定
路径（monitoring/soak、autonomous_engine PersistentState、
deployment/identity 按名 read_text 仍在）、backup/logrotate
扫描后按名读竞态（backup.py read_bytes 仍在）、evaluator
未钉住 claim/result 按名读（`_read_claim` dir_fd=None、
`_sync_result_written` result read_bytes 仍在，pinned 主
路径不受影响）、仓库自读（__file__/FROZEN/protocol）、
同 UID ABA/原地改写（探针复现缓存残留）。validation 内
剩余 by-name read_text/read_bytes 均为上述类别，无未披露
的扫描面读取。

新 P3（预存、披露完整性，下轮顺手修）：同类**写入**面未
逐项披露——p8 `write_outputs`（pack/manifest/template
write_text + pack_path.read_bytes）、fetch_yahoo
DATA_MANIFEST write_text、fetch_yahoo_extra write_text、
各实验结果 JSON write_text、p8_label_html OUT.write_text
均为固定路径按名写：植入 FIFO 可挂死、symlink 可覆写
目标。触发需同 UID 写仓库/输出目录，与已披露的状态/配置
固定路径同前提、fail 方向以挂死/覆写本项目输出为主，
不泄漏 holdout、不计数、不推进 >=13 门，故 P3 非 P2；
建议下轮或统一 `_write_tmp_no_follow`+replace，或在残留
清单中明示。另 `_write_tmp_no_follow` 陈旧单链接普通 tmp
在 lstat-open 间被换成另一单链接普通文件时仍会截断该
文件，属同 UID ABA 残留类，docstring 未点名此子情形，
一并披露即可。

## 全量回归（独立复跑）

隔离 worktree @70f2040，
`.venv/bin/python -m pytest tests validation -q`
（历轮口径 tests+validation；流水线 body 写 tests -q，
沿用历轮口径并在此注明）：**691 passed，656.11s，
exit 0**，与开发方 691 passed（654.07s）一致，基线
681+10。临时 worktree 用完已清理（开发方遗留的
/tmp/r28_pre、/tmp/r28_post 未动）。

## 冻结 manifest 独立重算

47/47 文件逐项重算（evaluator 常量归一化哈希，其余与
plain SHA256 一致，仅 holdout_evaluator.py 因归一化
不同，符合设计），重建 manifest JSON 字节 SHA256 =
`71e36ad4e333aacd0a17f8dc7776a1d97f8020b70934c3d35610dce38ba21dc2`，
与 FROZEN_SHA256.json 文件 SHA、evaluator
EXPECTED_MANIFEST_SHA256 常量三方一致，drift={}，
freeze_round=round28_guard_fifo_safe_read_p3；
experiments/REGISTRY.md 与 docs/L1_L12_ACCEPTANCE_MATRIX.md
中 SHA 同步核实存在且一致。

## 只读状态核对

- holdout：DATA_MANIFEST 只读计数 accumulated=1（1/13），
  evaluation_status=NOT_EVALUATED_ACCUMULATION_ONLY，
  written_new_days=[]（主 Agent 本轮 fetch today_et=
  20261230）；真实日文件 st_nlink=1 未受新 guard 影响。
  未看表现、未调参、未评估 E1-E25。
- 滑点：REAL n=0、PAPER_DEMO n=0，双池
  INSUFFICIENT_DATA（slippage_calibration_results.json
  实读），不称校准。
- P8：BLOCKED_HUMAN，模板 100 行 human_label 全空
  （labeled=0 实读），manifest status=BLOCKED_HUMAN
  sample_count=100。
- 真实环境五项：NOT VERIFIED，未执行（真实竞态时序/
  Windows/VM 重启/断电/真实成交均未验证，探针与 Mock
  不冒充真实环境）。

## 分级结论

- 第28轮范围（guard FIFO P3 + 同类修复）：**PASS**，
  无 P0/P1/P2，新 P3 一项如上（下轮修复或补披露）。
- STRATEGY_VALIDATION：PARTIAL（有效性 NOT VERIFIED，
  holdout 1/13 未达 >=13 门，滑点 n=0，P8 0/100）。
- REAL_ENVIRONMENT（五项）：NOT VERIFIED（未执行）。
- **NOT DEPLOYABLE**：策略有效性未证明，不连券商、
  不下单、不真钱。下一轮建议：修/披露上述写入面 P3，
  继续 holdout 积累（只落盘计数），P8 等 frank 盲标。
