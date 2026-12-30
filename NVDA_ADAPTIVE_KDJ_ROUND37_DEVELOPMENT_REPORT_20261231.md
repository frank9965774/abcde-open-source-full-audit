# 第37轮开发报告（2026-12-31，北京时间）

基线：HEAD dc331f7（第36轮独立审计 PASS，开发
3917c00+fd7eb72，895 tests，manifest55 SHA
66dcc22d72b224b0d45a846d0ae7a1133df0943494dd47105ea6a6f8d91ddbc8，
drift={}）。本轮唯一任务：修复第36轮审计新 P3-a 披露
（仓内 holdout manifest 陈旧）。开发方自报，待独立审计，
不自称 PASS。NOT DEPLOYABLE 不变。三脏文件
（NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt M、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md ??、
docs/label_replacement_record.md ??）未动未提交，
SHA256 前后一致（aa4d9b8d…/f1e42cb0…/e0a81d13…）。

## holdout 积累（先跑，只计数不看表现）

`.venv/bin/python -m validation.fetch_holdout` 实跑 exit0：
today_et=20261230，written_new_days=[]，
holdout_days_accumulated=1（1/13），
manifest_publish_status=PUBLISHED。20261228
cutoff/incomplete、20261229 already accumulated、
20261230（313 bars）cutoff/incomplete/current-day。
未看策略表现、未调参、未看 OHLC 统计。

## 问题与权威/legacy 关系查清

- 权威 holdout 目录：仓外数据家
  ~/.local/share/adaptive-kdj/data/holdout，由
  deployment.authoritative_home.authoritative_holdout_dir()
  解析，fetch_holdout.holdout_dir() 为唯一入口（无 env
  覆盖）；holdout 数据不进 git。fetch 实跑后权威计数
  1/13（20261229 complete）。
- legacy 目录 validation/holdout/：pre-round-2 仓内积累
  残留，仅 validation/fetch_holdout.py 的
  LEGACY_HOLDOUT_DIR + _migrate_legacy 引用（一次性复制
  进数据家、从不覆盖、legacy 原样留作历史）。全仓
  grep 无任何代码直读 legacy DATA_MANIFEST.json 作当前
  状态；sigpurify holdout_status / evaluator /
  holdout_integrity 均读权威目录日文件计数。误读面是
  人/外部审计/agent 直接读仓内文件。
- 修复前探针实测：legacy manifest SHA256
  aaa5286627e844580b28678e312e0ec4c8f52d19dfe1892896346b3b08a4a19b，
  today_et=20261229、holdout_days_accumulated=0、
  files=[]、无任何陈旧标记；权威 complete 计数=1。
  MISREAD_REPRODUCED=True（0 与 1 不一致且无标记）。

## 修复方案与理由（存根 + 迁移护栏，最安全）

选指针存根而非删除：删除会让 legacy 目录消失/迁移语义
变化且历史出处断裂；存根保留出处、明确指向权威目录。
也不把权威数据复制进仓（holdout 不进 git 口径不变，
复制即制造第二份会再次陈旧的状态）。

1. validation/holdout/DATA_MANIFEST.json 替换为存根：
   status=STALE_LEGACY_POINTER_NOT_CURRENT_STATE、
   do_not_use_as_current_holdout_state=true、warning、
   authoritative_holdout_dir + authoritative_source 指针。
   关键：任何层级无当前状态键——无
   holdout_days_accumulated/files/today_et/run_history/
   written_new_days，朴素按key读取无物可误读。原快照
   以 legacy_snapshot 留痕（original_sha256 aaa52866…、
   generated_utc/today_et/cutoff/accumulated/files/
   evaluation_status/run_history 条数，均带
   _at_snapshot 后缀），完整原字节在 git 历史
   （本轮提交之前）可查，历史信息不丢。
2. 代码护栏（fail-closed 防误读进数据家）：
   fetch_holdout 新增 LEGACY_STUB_STATUS 常量与
   _is_legacy_stub(name, raw)：仅 DATA_MANIFEST.json 且
   status 确切相等才认存根；真实 legacy manifest、损坏
   JSON、非 dict、错文件名一律非存根，保持原迁移/历史
   语义（歧义不抑制历史迁移）。_migrate_legacy 跳过
   存根，永不复制进权威目录——否则全新数据家会继承
   一份假 DATA_MANIFEST.json，prev-manifest 读取会静默
   重启 run_history。真实 legacy manifest 与日 CSV
   迁移行为逐字不变（既有 round2/26/27/28 迁移测试
   不回归，见下）。

## 新增测试（+9，validation/test_round37_legacy_holdout_stub.py）

存根状态/指针、无当前状态键（递归 key 扫描）、原快照
出处 SHA、_is_legacy_stub 确切识别矩阵（真实 manifest/
损坏/非 dict/错名/伪造 status 均非存根）、迁移跳过
存根但日 CSV 照迁、存根-only 迁移零移动、真实 legacy
manifest 仍迁移、真实仓内 legacy 目录迁移零移动、
权威目录 != legacy 目录。定向连同既有迁移测试
（test_eng_closeout_round2、test_security_round26、
test_security_round27_hardlink、test_round28_p2_fix）
47 passed。

## 全量回归

`.venv/bin/python -m pytest tests validation -q`（与第36轮
同一口径 tests+validation）全量实跑：**904 passed in
833.60s，exit0**（895+9 新增）。一次通过，无失败修复轮。

## 重冻结（fetch_holdout 在冻结55内）

fetch_holdout.py 与 freeze_manifest.py（freeze_round 改
round37_legacy_holdout_manifest_stub）变更触发重冻结：
55 文件，manifest SHA256
e8401cb01655b6950856d96f04c50a40a759e8e946480f7cc6ef829acb30609a
（取代 66dcc22d…），evaluator
EXPECTED_MANIFEST_SHA256 同步后复跑 freeze SHA 不变，
_drift()={} 实测。experiments/REGISTRY.md、
docs/L1_L12_ACCEPTANCE_MATRIX.md 追加第37轮条目同步
新 manifest。新增测试文件不在冻结清单（测试不入
transitive closure），清单仍 55。

## 独立自审（本轮 diff）

- 占位/假实现：无 TODO/FIXME/NotImplemented/placeholder
  （diff+新测试扫描零命中）。
- 未来函数：不涉及信号/窗口逻辑；存根不含任何未来
  数据，legacy_snapshot 为历史快照并明确标注。
- 隔离：无 V2/四版本/formal executor/supervisor/
  systemd/正式 DB 接线；不连券商、不下单、不付费；
  改动仅 fetch_holdout 迁移护栏 + 存根 + 冻结同步 +
  文档。扫描 broker/order/systemd/supervisor/formal
  零命中。
- 密钥：diff 与新文件扫描 token/password/secret/
  api-key 模式零命中；无任何 token 写入文件/日志/提交。
- 残余：存根 status 若被人为改掉，文件将按真实 legacy
  manifest 语义迁移（fail-closed 方向为保留历史而非
  抑制）；仓外历史报告中引用的旧 legacy 数值仍为当时
  快照，不回改。待独立审计确认，不自称 PASS。

## 状态口径（不变）

holdout 1/13 只计数未看表现、未评估；滑点 REAL/
PAPER_DEMO 双池 n=0，INSUFFICIENT_DATA；P8
BLOCKED_HUMAN，人工标签 0/100；ChatGPT 盲标待 frank
转发，未编造；真实环境五项 NOT VERIFIED；十二层
PASS 6 / PARTIAL 6 / FAIL 0 不变；NOT DEPLOYABLE。
