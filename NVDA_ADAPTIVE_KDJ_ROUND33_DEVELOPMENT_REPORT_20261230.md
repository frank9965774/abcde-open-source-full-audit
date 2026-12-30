# Round33 开发报告（2026-12-30，开发方，待独立审计，不自称 PASS）

唯一统一验收报告：含 Round32 新 P3x5 修复 + Claude 自主盲标
100 与交叉验证补充（frank 23:18 合并，不另开第二套）。

基线核实：HEAD 54422ff（Round32 独立审计 PASS 回填；开发
abc6f76、审计 6f541ef），分支 autonomous-12layer-20261229，
manifest 48 文件 SHA256
0d0e9eff435a5641c1aeab9d5e89389aa023f6fefbb1595a218e815f58aaf555，
789 passed。三脏文件（M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、
?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、
?? docs/label_replacement_record.md）原状未改未提交。

隔离：与 V2 无关；不连 Longbridge、不下单、不部署；不改
V2/V3.6/DB/资金/服务。NOT DEPLOYABLE。holdout 只读 1/13
未看表现 fetch 未跑。滑点 REAL/PAPER_DEMO 双池 n=0
INSUFFICIENT_DATA。P8 HUMAN_LABEL 0/100 BLOCKED_HUMAN。

## 1. Round32 新 P3x5 修复（修复前探针已复现）

修复前：classify_window(None/42) 抛 TypeError；
RecognitionConfig(window_bars=0, confirm_bars=0) 可构造；
manifest 48 不含 recognition；研究 JSON 无 truncated 披露
且 DOWNTREND 全负仍 candidate=TP0.4/SL0.3。

1. heartbeat 失败清理：SingleInstanceLock.acquire() 内
   heartbeat/entry 校验失败时清理 acquired=False、关闭 fh
   后再抛；运行期 heartbeat 校验失败同样清理，对象可复用、
   release 幂等。foreign entry 字节不变（测试实测）。
2. classify 入参校验：None/int/str/bytes/dict 等畸形入参
   一律 UNKNOWN 置信 0 不抛错；非法 cfg 对象同理。
   RecognitionConfig 构造校验：整数项 >=1、min_bars<=
   window_bars 且 >=6、浮点有限 >=0、比例项 <=1、
   max_gap/max_stale >0、require_timestamps 为 bool，
   违反抛 ValueError。
3. recognition 入 manifest：regime/recognition.py +
   validation/round32_regime_research.py 纳入
   EXTRA_FROZEN_FILES，manifest 48->50；AI 标注工件新增
   engine_file_sha256 + research_file_sha256 钉住可复现性。
4. 研究截断窗披露：signals 逐条 future_bars_available/
   truncated_horizon，汇总 truncated_horizon_signals=53/603
   并注明超时按末根 close、口径不完全同质；全负类别
   candidate_best_in_sample 改 null，另记
   best_in_sample_grid/net。研究重跑一致：20 天 603 信号、
   30 格 24 格扣费净负、假金叉 44-52%、正格仅样本内宽 TP，
   历史负结论不改。
5. 流式陈旧 bar 强制：时间戳重复/倒序、间隔 >
   max_gap_seconds(180)、形成中 bar（forming/closed=False）、
   now 判定陈旧 > max_stale_seconds(180) 或未来时间戳，
   均立即 UNKNOWN 置信 0；require_timestamps=True 时缺
   时间戳亦 UNKNOWN。残余披露：无时间戳且不传 now 时
   陈旧不可知，仍为调用方契约（默认 False 保研究/标注
   兼容，参数已披露）。

## 2. Claude 自主盲标 100 + 交叉验证（补充合并）

独立文件 experiments/round33_claude_labels/：
labeling_script.py（SHA256 653022fb…）、
claude_labels_100.json（ff21fa8b…）、.csv（9f5df3af…）、
cross_validation.json（24ea14a3…）。
方法独立于 recognition 评分：OLS 斜率/R2 + 半窗均值 +
峰谷位置与回吐比例，阈值全在脚本披露。
未来数据泄漏检查：脚本只打开 p8_label_pack.json、只取
每样本自身 30 根 OHLC，human_label 断言 null；未读原
AI 标签、未来价格/收益、signals、holdout。盲标文件
落盘后才做对比。P8 人工标签隔离不变（0/100，未代填）。

Claude 分布：UPTREND 13 / DOWNTREND 7 / RANGE 18 /
RALLY_FADE 30 / DIP_REBOUND 16 / UNKNOWN 16。
原 AI 分布：9 / 8 / 21 / 21 / 14 / 27（不变）。
交叉验证：一致 61/100，Cohen kappa 0.522。逐类（AI
口径一致数）：UPTREND 8/9、DOWNTREND 5/8、RANGE 12/21、
RALLY_FADE 20/21、DIP_REBOUND 7/14、UNKNOWN 9/27。
主要分歧：UNKNOWN->RANGE 6、RANGE->DIP_REBOUND 5、
UNKNOWN->DIP_REBOUND 4、DIP_REBOUND->RALLY_FADE 4。
解读：形态类 RALLY_FADE 高一致；UNKNOWN/RANGE 边界与
DIP_REBOUND 判定分歧最大，说明阈值/类别边界未验证，
不得据此调参冒充验证（同批标签禁 train+validate）。
两者均非人工真值。
ChatGPT 盲标：五批包待 frank 转发，结果尚未收到，
状态 PENDING，未伪造任何 ChatGPT 结果；回收后只算
一致率，仍非人工真值。

## 3. 测试与 manifest

+29 测试 validation/test_round33_p3_fixes.py（锁清理、
畸形入参/config、流式数据质量、manifest 锚定、截断
披露）。定向 round33+round32：39 passed。
全量 `.venv/bin/python -m pytest tests validation -q`：
818 passed in 669.49s, exit 0（基线 789 + 29）。原始日志
logs/round33_full_pytest.log（gitignored，本地保留）。
注：首轮全量在约 52% 时因服务重启被 SIGTERM，非测试
失败；已完整重跑，以重跑日志为准。
重冻结 50 文件 manifest SHA256
725fda4980a1c33c999ac95e05bfefcab7b238fc8a823bc8115ddae51f9d28a7
drift={}（取代 0d0e9eff；freeze_round
round33_p3x5_regime_manifest_streaming；registry/matrix/
evaluator 同步，freeze 复跑 SHA 不变）。

## 4. 分域状态（不自宣布独立审计 PASS）

- CODE_SECURITY：P3x5 已修待独立审计；既有残余 P3
  （事后检出非预防、lock 心跳窗口、pin 跟随、umask
  窗口、ctime 同 tick、replace 无目录 fsync）不称清零。
- STRATEGY_VALIDATION：PARTIAL / 有效性 NOT VERIFIED。
  603 金叉 24/30 格净负、标签一致率 61% kappa 0.522、
  holdout 1/13 未评估、滑点 n=0、P8 0/100。
- REAL_ENVIRONMENT：NOT VERIFIED（五项未执行）。
- DEPLOYMENT：FAIL / NOT DEPLOYABLE，不接执行。
- P8_HUMAN_LABELING：BLOCKED_HUMAN 0/100。

## 5. 十二层状态

不删减不降标准：PASS 6（L2/L3/L7/L9/L10/L12）/
PARTIAL 6（L1/L4/L5/L6/L8/L11）/ FAIL 0。L4 仍
PARTIAL：六类引擎阈值未样本外验证、标签分歧未解、
P8 0/100。详见 docs/L1_L12_ACCEPTANCE_MATRIX.md 第33轮。

## 下一轮计划

1. Round33 独立审计（P3x5 探针、Claude 盲标独立性/
   泄漏检查复算、manifest 50 drift）。
2. frank 转发 ChatGPT 五批盲标，回收后三方一致率
   （仍非人工真值）；P8 继续等 frank 本人。
3. Regime 样本外验证设计（新开发日、预注册阈值、
   信号去重/持仓约束），禁用 holdout 调参。
4. 滑点双池积累；真实环境五项维持 NOT VERIFIED。
