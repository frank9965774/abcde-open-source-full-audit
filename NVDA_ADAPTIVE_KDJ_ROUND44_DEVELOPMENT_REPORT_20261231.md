# NVDA Adaptive KDJ 第44轮开发报告（2026-12-31，北京时间）

开发方报告，待独立审计，不自称 PASS。NOT DEPLOYABLE。
仅研发 staging：不连券商、不下单、不改生产/V2/formal。

## 基线

HEAD 97fcb15（第43轮审计 PASS a9d7f1d，开发 7e26649，
970 passed，manifest55
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
审计/日报 Raw HTTP200 逐字节一致已回填）。第43轮审计
报告为流水线未跟踪产物，整合指令下先核真实 HEAD
6fd394f 无并发、复核探针 7/7 + 定向 30 passed + manifest
重算逐字节一致后提交审计，未重复审计。四脏文件不碰、
不提交、不删除，sha256 开始/结束一致：ALL.txt aa4d9b8d…、
ROUND41_REAUDIT 922257c4…、BOOTSTRAP f1e42cb0…、
docs/label_replacement_record.md e0a81d13…。

## 本轮任务

1. 修第43轮审计新增 P3（披露级，fail-closed）：
   build_table 零行时（today_et 早于 cutoff / today 畸形）
   敌意 get 的 fetched 因 get 从未被调用而不标
   fetched_malformed。
2. 策略样本外预注册（不调参、不删失败样本、不放宽）。

## 探针（修复前/后）

自写探针 10 项：修复前 **6/10**（零行 hostile-get /
hostile-__eq__ 键 / __class__ 伪装 dict / 畸形 today
均未标 malformed；非 Mapping 已标），修复后 **10/10**。

## 修复

validation/holdout_integrity.py build_table 入口预检：
Mapping 型 fetched 先做一次披露专用 get(CUTOFF) 探针
（返回值丢弃）+ 上限 4096 的键扫描（合法 fetched 键为
真实 str 日期戳；非真实 str 键/敌意迭代即 malformed）。
畸形时 fetched_malformed=True、按无 fetched 披露处理，
on-disk 计数与 fetched=None 完全一致，不推进任何门；
正常 fetched 摘要不变（不新增键，测试锁定）。
残余披露（代码注释明文）：get 仅对其他日期戳抛错且键
全为真实 str 时，有行靠逐行 get 捕获，零行不检出。

## 策略样本外预注册

experiments/ROUND44_OOS_PREREGISTRATION_20261231.md：
holdout 达 13 完整日（evaluator 为门权威）前冻结评估
口径——主指标扣费+实测滑点后每笔净期望、滑点 n=0
只能 INSUFFICIENT_DATA、去重/单仓按 round41 规则、
Regime 六类分层、失败样本全保留、禁止 holdout 调参/
挑格/插值。未看 holdout、未 fetch、未调参。

## 测试与冻结

- 新增 tests/test_round44_zero_row_fetched.py 10 项；
  定向（round44+43+42+41）40 passed。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  **980 passed in 692.67s，exit 0**（基线 970 + 新增 10）。
- holdout_integrity.py 不在冻结 55 文件内，本轮未触
  冻结文件，manifest 不变：55 文件
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  drift={}（build_manifest 重算与落盘逐字节一致），
  freeze_round 仍 round43_p3_spoof_getattr_fetched；
  registry/matrix 本轮条目只写短 SHA，避免历史 SHA
  恰好一次锁定被破坏，历史条目未改写。
- diff 密钥扫描：无 token/密钥/.env 新增。

## 诚实状态口径（四分）

代码安全：第43轮审计 P3 已修，待独立审计。
策略：负结果不变，样本外预注册 only，不宣称盈利；
测试 PASS 非盈利。真实环境：五项 NOT VERIFIED。
部署：NOT DEPLOYABLE，不解除任何闸门。
holdout 1/13 只计数未看未 fetch；滑点双池 n=0
INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100；十二层
PASS 6 / PARTIAL 6 / FAIL 0 不变。
