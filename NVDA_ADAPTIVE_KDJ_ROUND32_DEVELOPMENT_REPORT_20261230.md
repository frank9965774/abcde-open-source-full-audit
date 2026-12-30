# Round32 开发报告（2026-12-30，开发方，待独立审计，不自称 PASS）

基线核实：HEAD a58d17b（Round31 独立审计 PASS，开发 399bdf4），分支
autonomous-12layer-20261229，manifest 48 文件 SHA256
2cd1cd63aa869cafe995859ed08a52dc3cbcf7e5222bba5d7c7275c0476328ec
（实测一致）。三脏文件（NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、
docs/label_replacement_record.md）原状未改未提交。

隔离：不连券商、不下单、不付费；不改 V3.6 四正式/V2/supervisor/
systemd/正式 DB；不部署。NOT DEPLOYABLE。真实环境五项 NOT VERIFIED。
holdout 只读 1/13，未看表现、未调参、fetch 未跑。滑点 REAL/PAPER_DEMO
双池 n=0 INSUFFICIENT_DATA。P8 HUMAN_LABEL 0/100 BLOCKED_HUMAN，
禁 AI 代填（AI_LABEL 独立文件，见 AI 标注报告）。

## 1. Round31 收尾 P3（详见安全整改报告）
write_new_file_exclusive 与 lock 文件补写后/开后 entry identity 校验；
atomic_write_bytes / no_replace 补发布后校验；verify_open_file_entry
供 lock 心跳写后复验（reliability.heartbeat 已接入）。修复前探针复现
静默成功，修复后结构化拒绝、foreign entry 不被覆盖。残余 P3 如实
披露（见安全报告），不宣称零 P3。

## 2. Regime Recognition Engine（独立模块 regime/recognition.py）
不改正式执行、不接交易。六类 UPTREND/DOWNTREND/RANGE/RALLY_FADE/
DIP_REBOUND/UNKNOWN。特征：净变化%、效率比|sma10-窗均|、sma10 斜率、
窗口幅度、收盘区间位置、峰/谷位置与冲高回落/急跌反弹腿、ATR14%、
up_close_ratio、last5 变化、close_vs_sma10。逐类证据分 [0,1]，
胜者须 score>=0.45 且 margin>=0.08，否则 UNKNOWN；非法/不足数据
UNKNOWN 置信度 0。参数全部在 RecognitionConfig 默认值披露
（trend 0.35%、range 0.25%、shape leg 0.35%、retrace 0.40 等），
未用 holdout、未用 P8 样本调参（引擎先于标注写成）。

状态转换/抗噪：流式 RegimeRecognitionEngine，候选须连续确认
3 根（直接趋势反转 5 根）、切换后最短持续 5 根、弱证据 UNKNOWN
宽限 3 根后回落 UNKNOWN、坏数据立即 UNKNOWN。RANGE->UPTREND、
UPTREND->RALLY_FADE、DOWNTREND->DIP_REBOUND、DIP_REBOUND->
DOWNTREND 等均走同一确认/持续门，转换记录可审计。开发数据流式
分布与转换计数见策略验证报告。

## 3. AI 独立标注 100 样本（详见 AI 标注报告）
分布：UPTREND 9 / DOWNTREND 8 / RANGE 21 / RALLY_FADE 21 /
DIP_REBOUND 14 / UNKNOWN 27。独立文件 experiments/round32_regime/
ai_labels_100.json|csv（含理由/置信度/特征/分数/SHA 身份），原
pack（789ef2f5）/pack_anchor/CSV/HUMAN_LABEL 未改。ChatGPT 分批包
5x20（盲包，无 AI_LABEL 防锚定，UID 映射保留），尚未获得结果。

## 4. 自适应应对研究（详见策略验证报告）
开发数据 20 天、603 个 KDJ9 金叉信号、六类分组、TP/SL 网格、
扣费+假设滑点。结论：多数格净期望为负；少数正格为样本内网格
选择，样本外/PAPER_DEMO 未验证，禁投入交易。

## 5. 测试与 manifest
+10 测试 validation/test_round32_regime_safe_io.py。
全量 `.venv/bin/python -m pytest tests validation -q`：
789 passed in 680.95s，exit 0（基线 779 + 10）。
重冻结 48 文件 manifest SHA256
0d0e9eff435a5641c1aeab9d5e89389aa023f6fefbb1595a218e815f58aaf555
drift={}（取代 2cd1cd63；freeze_round
round32_regime_safe_io_entry_checks；registry/matrix/evaluator 同步，
evaluator EXPECTED_MANIFEST_SHA256 已更新并复跑 freeze SHA 不变）。

## 下一轮计划
1. Round32 独立审计（P3 修复探针、Regime 引擎、AI 标注独立性、
   研究口径复算）。
2. frank 转发 ChatGPT 五批盲标，回收后与 AI_LABEL 对照一致率
   （仍非人工真值；P8 HUMAN_LABEL 继续等 frank 本人）。
3. Regime 引擎样本外验证设计（新开发日数据、预注册阈值，
   禁用 holdout 调参）；信号去重/持仓约束下重跑研究。
4. 滑点双池继续积累（n=0）；真实环境五项维持 NOT VERIFIED。
