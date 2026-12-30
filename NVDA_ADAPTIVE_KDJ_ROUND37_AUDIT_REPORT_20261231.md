# 第37轮独立审计报告（2026-12-31，北京时间）

审计对象：开发提交 add1b2a + f78eda2（队列 Raw 回填；
基线 dc331f7，第36轮独立审计 PASS，895 tests，
manifest55 66dcc22d）。审计方与开发方独立，自写探针、
修复前 worktree 复现、隔离 worktree 全量复跑，不信任
开发自报。结论：**PASS（第37轮范围）**。无 P0/P1/P2，
第36轮审计新 P3-a CLOSED。NOT DEPLOYABLE 不变。

## 改动范围核对

git diff dc331f7..add1b2a 共 12 文件，与开发声称一致：
validation/fetch_holdout.py（LEGACY_STUB_STATUS +
_is_legacy_stub + _migrate_legacy 跳过存根）、
validation/holdout/DATA_MANIFEST.json（陈旧快照换指针
存根）、validation/test_round37_legacy_holdout_stub.py
（+9 测试）、FROZEN_SHA256.json + freeze_manifest.py +
holdout_evaluator.py（重冻结同步）、REGISTRY/matrix/
queue/status/daily 文档、开发报告。f78eda2 仅队列
Raw 回填。代码/JSON diff 扫描 TODO/FIXME/
NotImplemented/placeholder/token/password/secret/
api-key/broker/systemd/supervisor/place_order/
longbridge/formal 零命中（命中仅开发报告自述行）。
无券商/下单/V2/formal executor/supervisor/systemd
接线，无未来函数（不涉及信号/窗口逻辑）。三脏文件
原样未动未提交，SHA256 与开发报告一致
（aa4d9b8d…/f1e42cb0…/e0a81d13…）。
开发报告 Raw 独立核实：HTTP200，逐字节一致。

## 修复前复现（临时 worktree@dc331f7）

仓内 validation/holdout/DATA_MANIFEST.json SHA256
aaa5286627e844580b28678e312e0ec4c8f52d19dfe1892896346b3b08a4a19b，
today_et=20261229、holdout_days_accumulated=0、
files=[]、run_history 6 条、无任何陈旧标记；权威数据家
~/.local/share/adaptive-kdj/data/holdout 仅列文件名
计数：DATA_MANIFEST.json + nvda_20261229_1m.csv，
complete 日计数=1。0 与 1 不一致且无标记，
MISREAD_REPRODUCED=True，原缺陷真实存在。
全仓 grep：legacy 目录仅 fetch_holdout 的
LEGACY_HOLDOUT_DIR/_migrate_legacy 引用，无代码直读
legacy manifest 作当前状态，误读面为人/外部审计，
与开发查清一致。

## 自写探针（74 项，仓外运行不入仓）

_is_legacy_stub 矩阵 44 项 + 存根内容 7 项 + 迁移
21 项 + 编码边角 2 项，全部如预期（1 项探针预期
写反已核实非缺陷：UTF-8 BOM 前缀存根实际被
json.loads 识别为存根并跳过迁移，方向更安全）。

- 确切识别：真存根、最小 status、status+当前状态键
  （accumulated=999/run_history/files/today_et 伪造）
  一律认存根并整体跳过，伪造状态永不进数据家；
  空白填充、UTF-16、UTF-8 BOM、Unicode 转义 status、
  2MB 大载荷、5000 层深嵌套均正确识别不崩溃；
  str/bytearray raw 亦识别。
- 近似/伪造不误认：status 小写/前后空格/前后缀/
  "STALE"/空/null/int/bool/list/dict、嵌套 status、
  "status " 键、"Status" 键、真实 legacy、异 status、
  空 dict、损坏/截断 JSON、非 dict、raw None/空/
  dict/int 对象，全部非存根，保持原迁移语义，
  歧义不抑制历史。重复键按 JSON 标准末键胜：
  末键确切=存根跳过，末键异值=迁移。
- 文件名确切：csv 名、小写名、大写扩展名、路径名、
  尾空格名、None 名均非存根。
- 存根内容：递归 key 扫描任何层级无
  holdout_days_accumulated/files/today_et/run_history/
  written_new_days/cutoff_exclusive/generated_utc/
  evaluation_status/skipped/gate/yahoo_url 当前状态键
  （仅 *_at_snapshot 后缀历史键）；status 确切、
  do_not_use_as_current_holdout_state=true；
  legacy_snapshot.original_sha256 与修复前文件实算
  SHA 一致，today/accumulated/files/run_history 条数/
  generated/cutoff/evaluation 各字段与原快照逐项一致；
  存根不含权威日 CSV 文件名、无 OHLC 内容，
  权威 holdout 数据未拷入仓库（git ls-files
  validation/holdout 仅存根一文件，无日 CSV 入仓）。
- 迁移行为：存根-only 零移动、目标空、无假
  DATA_MANIFEST；存根+日 CSV 仅 CSV 逐字节迁移；
  真实 legacy manifest+CSV 逐字节照迁；近似 status/
  损坏/非 dict manifest 照迁（历史保留）；
  symlink 存根、硬链接存根、目录冒充 manifest 均不
  洗白进数据家且 CSV 照迁不崩溃；目标已有真实
  manifest 时存根/真实 legacy 均不覆写；
  target==legacy、legacy 缺失均返回 []；真实仓内
  legacy 目录迁移零移动、存根字节不变。
- 观察（非缺陷）：存根内容置于其他文件名
  （foo.json/DATA_MANIFEST.JSON）会按普通文件迁移，
  但非 manifest 名、不被任何读取面当状态，无害；
  存根 status 若被人为改掉则按真实 legacy 语义迁移，
  fail-closed 方向为保留历史，开发已披露。

## 全量回归（隔离 worktree 独立复跑）

临时 worktree@f78eda2，.venv/bin/python -m pytest
tests validation -q -p no:cacheprovider：
**904 passed in 861.95s，exit0**（开发自报
904/833.60s 单独计）。895+9 与新增测试数一致。

## 重冻结独立重算

build_manifest() 独立重算：55 文件，freeze_round=
round37_legacy_holdout_manifest_stub，manifest SHA256
e8401cb01655b6950856d96f04c50a40a759e8e946480f7cc6ef829acb30609a，
与仓内 FROZEN_SHA256.json 逐字节一致，
evaluator EXPECTED_MANIFEST_SHA256 一致，
_drift()={}。fetch_holdout.py 在冻结 55 内，存根与
新增测试不在清单内（与开发声称一致）。REGISTRY.md
与 L1_L12_ACCEPTANCE_MATRIX.md 均同步新 SHA 并标注
取代 66dcc22d，evaluator 同步，三处一致。

## 状态口径（只读核对，未看表现）

holdout 权威目录仅文件名计数 1/13（主 Agent 本轮
fetch written=[]），未看 OHLC/策略表现、未调参；
滑点 REAL/PAPER_DEMO 双池 n=0，INSUFFICIENT_DATA
（slippage_calibration_results.json 实查）；P8
BLOCKED_HUMAN，人工标签 0/100（p8_label_pack.json
human_label 全空实查）；ChatGPT 盲标待 frank 转发，
未编造；真实环境五项 NOT VERIFIED；十二层
PASS 6 / PARTIAL 6 / FAIL 0 不变；NOT DEPLOYABLE，
不自称可部署。单日/样本内结果不证明盈利。

## 残余

无新增 P0/P1/P2/P3。第36轮 P3-a CLOSED。既有残余
不变：holdout 1/13 未达 >=13 门、滑点 n=0、P8
BLOCKED_HUMAN 0/100、真实环境五项 NOT VERIFIED、
研究负结论（603 金叉 24/30 格扣费净负）未被本轮
触碰。存根 status 人为篡改、其他文件名存根内容
迁移两观察见上，定级无害不立项。
