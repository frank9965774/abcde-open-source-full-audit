# 第33轮独立审计报告（2026-12-30，北京时间）

审计对象：开发提交 597b48673ef0b63404e94817c81429cd3dd06335
（ENG round33），基线 54422ff（第32轮独立审计 PASS 回填，
789 tests，manifest 48 文件 0d0e9eff）。审计员与开发分开，
只读审计不改开发代码；本提交仅含本报告与状态回填。
三脏文件原状未动未提交（审计开始时 SHA256：
NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md f1e42cb0…、
docs/label_replacement_record.md e0a81d13…）。
隔离：与 V2 无关，不连 Longbridge、不下单、不部署，
不改 V2/V3.6。diff 20 文件扫描无券商/下单接线、无
token/密钥（仅文档隔离声明）。NOT DEPLOYABLE。

## 结论：PASS（第33轮范围）

无 P0/P1/P2。第32轮新 P3x5 实质 CLOSED（探针修复前/
后对照见下）；新发现均为 P3 残余/披露类（见第5节），
定级与历轮一致，不清零宣称。Claude 盲标脚本级泄漏
检查通过、交叉验证独立复算一致；过程级盲性 NOT
VERIFIED（见第3节）。研究负结论未改：603 信号
24/30 格扣费净负，正格仅样本内宽 TP，不证明盈利。

## 1. HEAD / diff / manifest / 全量复跑

- 真实 HEAD = 597b486，与声称一致；基线 54422ff 为其
  父提交链前一提交，diff 20 文件 +3014/-23，与开发
  报告范围一致（reliability/recognition/research/
  freeze/evaluator + Claude 工件 +29 测试 + 状态文档）。
- manifest 独立重算：50 文件，build_manifest() 与盘上
  FROZEN_SHA256.json 逐项相等，文件 SHA256 =
  725fda4980a1c33c999ac95e05bfefcab7b238fc8a823bc8115ddae51f9d28a7，
  _drift() = {}，evaluator EXPECTED 常量、REGISTRY、
  L1_L12 矩阵三处同步。regime/recognition.py 与
  validation/round32_regime_research.py 已入
  EXTRA_FROZEN_FILES（48->50）。
- 隔离 worktree @597b486 全量复跑
  `pytest tests validation -q`：818 passed in
  676.64s, exit 0（审计独立复跑）
  （开发自报 818 passed 669.49s exit0，单独计）。
  worktree 中 22 个 CSV 显示 CRLF 幻影 modified，
  字节与 HEAD 一致，非 drift、非本轮改动。

## 2. Round32 P3x5 修复探针（自写，修复前 worktree@54422ff 对照）

修复前复现：classify_window(None/42) 抛 TypeError；
RecognitionConfig(window_bars=0, confirm_bars=0) 可构造；
manifest 48 不含 recognition；研究 JSON 无 truncated
披露且 DOWNTREND 全负 candidate=TP0.4/SL0.3；流式
重复时间戳无强制。

修复后 @597b486 自写探针：
1. heartbeat 失败清理 CLOSED：acquire 期 entry 换名
   （monkeypatch verify 窗口换 foreign）-> ValueError，
   acquired=False、fh=None、foreign 字节不变，release
   幂等，对象可复用再 acquire 成功；运行期 heartbeat
   换名同样清理；acquire 期 fsync 失败同样清理可复用；
   双 acquire AlreadyRunning 且原持有不受损；第二实例
   被拒、第一实例释放后可获取。残余见 P3-a。
2. classify 入参/config CLOSED（主体）：None/int/str/
   bytes/dict/float/set/list-of-None/list-of-int/非法
   cfg 对象一律 UNKNOWN 置信0 不抛错；config 16 种
   非法构造（window0/bool/float、min_bars 5/31、
   confirm0、负/NaN/inf、ratio>1、max_gap/stale<=0、
   require_timestamps 非 bool）全 ValueError；frozen
   不可变。残余见 P3-b（零分母）。
3. recognition 入 manifest CLOSED：见第1节；AI 工件
   engine_file_sha256 ef53346c… / research_file_sha256
   f2bf5c9c… 与盘上文件实算一致；AI 标签用新引擎
   重跑 100/100 与工件一致，分布 U9/D8/R21/RF21/
   DR14/UNK27 不变。残余见 P3-e。
4. 截断窗披露 CLOSED：signals 逐条
   future_bars_available/truncated_horizon，汇总
   53/603 独立复算一致（future<30 恰 53）；全负类别
   candidate=null（DIP_REBOUND/DOWNTREND/RANGE），
   best_in_sample_grid/net 另记；30 格未舍入均值
   复算 24 格净负（DOWNTREND 最佳 -0.000023%），
   6 正格仅 RALLY_FADE/UNKNOWN/UPTREND 宽 TP 样本内，
   成本 0.0454%/信号，负结论未改。残余见 P3-f。
5. 流式陈旧强制 CLOSED（主体）：require_timestamps
   正常推进可确认 UPTREND；重复/倒序/间隔>180s/
   forming=True/closed=False/陈旧(now)/未来时间戳/
   非法时间戳/require 时缺时间戳/非法 now（有 ts 时）
   均立即 UNKNOWN 置信0；gap 后下一根、stale 后同窗
   fresh now 均可恢复（不永久锁死）；无 ts 无 now
   披露契约与报告一致。残余见 P3-c/P3-d。

## 3. Claude 盲标 100 + 交叉验证（泄漏检查）

- 脚本级泄漏：labeling_script.py AST/文本检查仅
  read_bytes 打开 validation/p8_label_pack.json 与自身
  （算 SHA），只写自身输出两文件；每样本只取 30 根
  OHLC + sample_id/anchor，human_label 断言 null；
  不 import recognition、不打开 ai_labels/signals/
  holdout/未来行情。pack 文件本身含日期/features/
  source_file 字段，脚本未取用（代码级成立）。
- 独立重跑脚本：输出 json ff21fa8b…、csv 9f5df3af…
  与提交工件逐字节一致；脚本 SHA 653022fb… 与工件
  内钉一致；pack SHA 789ef2f5… 不变；anchor 逐条
  与 pack 一致；CSV 与 JSON 一致；HUMAN_LABEL 全
  null/空，P8 0/100 隔离不变。
- 交叉验证独立复算：Claude U13/D7/R18/RF30/DR16/
  UNK16，AI U9/D8/R21/RF21/DR14/UNK27，一致 61/100，
  pe=0.1837，kappa=0.5222（报告 0.522 舍入无误）；
  逐类 8/9、5/8、12/21、20/21、7/14、9/27 与分歧
  明细逐项复算一致。
- ChatGPT：仓库内无 ChatGPT 结果工件，仅 PENDING
  状态声明（五批包为第32轮既有文件），未伪造。
- 过程级盲性 NOT VERIFIED：阈值由开发方在 AI 标签
  已存在于仓库后编写，脚本级未读可证、编写者未看
  不可证；61% 一致率本身不构成调参证据，但不得
  宣称双盲/独立验证。两者均非人工真值，禁同批
  train+validate，报告口径正确。

## 4. 四状态 + P8 + 十二层

- CODE_SECURITY：PASS（本轮范围）；既有残余 P3
  （事后检出非预防、lock 心跳窗口、pin 跟随、umask
  窗口、ctime 同 tick、replace 无目录 fsync）+
  本轮新 P3（第5节）不称清零。
- STRATEGY_VALIDATION：PARTIAL / 有效性 NOT
  VERIFIED。603 信号 24/30 格净负、标签一致 61%
  kappa 0.522、holdout 1/13 未评估（fetch 未跑、
  未看表现）、滑点 REAL/PAPER_DEMO n=0
  INSUFFICIENT_DATA、P8 0/100。
- REAL_ENVIRONMENT：NOT VERIFIED（五项未执行）。
- DEPLOYMENT：FAIL / NOT DEPLOYABLE，不接执行。
- P8_HUMAN_LABELING：BLOCKED_HUMAN 0/100。
- 十二层：PASS 6（L2/L3/L7/L9/L10/L12）/ PARTIAL 6
  （L1/L4/L5/L6/L8/L11）/ FAIL 0，与矩阵一致；
  L4 仍 PARTIAL（阈值未样本外验证、标签分歧未解、
  P8 0/100）。

## 5. 新 P3 明细（下一轮修/披露，无 P0/P1/P2）

- P3-a lock 运行期写失败未清理：heartbeat 的
  seek/write/fsync 失败（探针：fsync 注入失败、fh
  外部关闭）时 acquired 仍 True（仅 verify 失败
  清理）；release 在 fh 已关闭时抛 ValueError
  （状态已清理 acquired=False）。fail-closed 方向，
  但与“heartbeat 失败清理”声称不完全一致。
- P3-b config 零分母崩溃：range_change_pct=0 或
  efficiency_range=0 为合法构造（>=0），平盘窗口
  classify 抛 ZeroDivisionError，违反“never raises”
  字面声称。研究模块无执行接线、崩溃为 fail-closed，
  定 P3；修法为构造拒绝 0 或评分守卫。
- P3-c 流式只查末根：forming=1/closed=0（非 bool）
  不强制；窗口中段 forming/重复 ts 不检出。末根
  语义对流式大体合理，但声称应限定“末根 bool 标志”。
- P3-d 流式契约边角：毫秒时间戳喂入时每根间隔
  60000>180 恒 UNKNOWN（秒单位契约未在参数名外
  明示）；generator 输入被数据质量检查消费后
  classify 见空 -> UNKNOWN 置信0（fail-closed）；
  无 ts 时非法 now 被忽略。
- P3-e 标注工件未冻结：labeling_script.py 与
  Claude 工件不在 manifest50 内（靠工件内 SHA 钉
  脚本、脚本可重跑逐字节一致，风险低）；交叉验证
  生成脚本未提交，仅结果 JSON（已独立复算一致）。
- P3-f 披露小瑕：DOWNTREND best_in_sample_net_pct
  舍入为 -0.0 掩盖 -0.000023；REGISTRY/矩阵第33轮
  条目未提 Claude 盲标/kappa（状态/队列/日报/开发
  报告有），同步不完全。

## 6. 下一轮建议

1. 修 P3-a/P3-b（清理全覆盖 + 零分母），P3-c/d
   限定声称或补强制，P3-e/f 补冻结/同步。
2. frank 转发 ChatGPT 五批盲标后三方一致率（仍非
   人工真值）；P8 继续等 frank 本人 0/100。
3. Regime 样本外验证预注册设计；禁用 holdout 调参。
4. 滑点双池积累；真实环境五项维持 NOT VERIFIED；
   NOT DEPLOYABLE 不变。
