# 第34轮开发报告（2026-12-31，北京时间）

开发方报告，待独立审计，不自称审计 PASS。基线 HEAD
58ec5f2（第33轮独立审计 PASS，开发 597b486，818 passed，
manifest 50 文件 725fda49）。本轮修复第33轮审计报告
（NVDA_ADAPTIVE_KDJ_ROUND33_AUDIT_REPORT_20261230.md）第5节
新 P3-a..P3-f。三脏文件（NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、
docs/label_replacement_record.md）未碰未提交。
最高隔离不变：只改本项目，不接入/修改 V2/四版本/formal
executor/supervisor/systemd/正式DB，不连券商、不下单、
不付费。NOT DEPLOYABLE。

## P3-a lock 运行期写失败清理 + release 幂等

deployment/reliability.py：heartbeat 全程（seek/truncate/
write/flush/fsync/entry-verify）任一失败都清理
acquired=False、fh=None（关闭释放 flock），与 verify 失败
一致；对象可复用再 acquire。foreign 目录项被换入时写只落
本进程 inode，foreign 字节不变（测试注入 fsync 失败+
换名验证）。release 对 fh 已外部关闭不再抛错：跳过解锁、
始终清理状态，重复 release 幂等；关闭本身释放 flock，
之后可重新 acquire。

## P3-b config 零分母

regime/recognition.py：RecognitionConfig 构造拒绝
range_change_pct=0 与 efficiency_range=0（RANGE 评分分母）；
评分另加防御守卫（零分母按精确匹配计分，覆盖
object.__setattr__ 绕过构造的情形）；classify_window 整体
包装永不抛错，畸形入参/config 一律 UNKNOWN 置信0。
平盘窗口不再抛 ZeroDivisionError。

## P3-c 流式全窗口强制

流式数据质量检查从只查末根扩到整个分类窗口（最后
window_bars 根）：forming/closed/is_closed 任意真假值
（True/1/1.0、False/0/0.0）任一窗口 bar 出现即 UNKNOWN
置信0；窗口内任意位置重复/倒序时间戳检出。故障持续到
问题 bar 被修正/移除或滑出窗口（非永久锁死，已在模块
文档披露）。窗口内间隔过大（如隔夜）本身不故障，间隔
强制仍在相邻两次 update 的末根时间戳之间。

## P3-d 流式契约边角

- 秒单位契约明示：bar ts/timestamp/time/epoch 与
  update(now=...) 均为秒级 epoch（模块文档+config 注释+
  update docstring）；毫秒 ts/now（量级 >=1e11）明确
  UNKNOWN 拒绝并在 reason 写明契约，不自动换算；相对
  毫秒间隔过大时 reason 带实际间隔秒数与“检查是否误传
  毫秒”提示。
- generator/iterator 输入在 update 内只物化一次，同一
  rows 供数据质量检查与 classify，不再被消费空。
- now 非 None 时恒校验（有限数值、秒级），无 bar 时间戳
  时非法 now 不再被静默忽略；窗口时间戳部分缺失故障
  （require_timestamps 时窗口内任一缺失亦故障）。

## P3-e 标注工件入冻结

EXTRA_FROZEN_FILES 新增 5 文件：experiments/
round33_claude_labels/labeling_script.py、
claude_labels_100.json、claude_labels_100.csv、
cross_validation.json、cross_validation_script.py（新增）。
交叉验证生成脚本此前未提交，本轮补写可复现脚本：由
ai_labels_100.json 与 claude_labels_100.json 按 sample_id
连接（anchor 校验相等、HUMAN_LABEL 断言 null）重算分布/
一致/per-class/分歧/kappa，逐字节复现既有
cross_validation.json（SHA256 24ea14a3…，agree 61/100，
kappa 0.5222）。manifest 50->55，重冻结（见下），
registry/matrix/evaluator 同步。

## P3-f -0.0 舍入披露 + registry/矩阵同步

validation/round32_regime_research.py：期望/合计改由未
舍入逐信号值计算，显示 6 位小数，-0.0 规范化为 0.0，
grid 与 best 新增 *_unrounded 全精度披露字段，逐信号
outcomes 新增 net/gross_pct_unrounded，结果新增
rounding_note。DOWNTREND 最佳格 best_in_sample_net_pct
由 -0.0 变为 -2.1e-05（未舍入 -2.092e-05，约
-0.000021%），candidate 仍 null（按未舍入均值判正负）。
experiments/REGISTRY.md 与 docs/L1_L12_ACCEPTANCE_MATRIX.md
补第34轮条目，含 Claude 盲标分布/一致 61/100/kappa
0.5222 同步（第33轮条目此前未提）。

## 研究重跑（口径不变）

recognition.py 与研究脚本变更后重跑
validation.round32_regime_research：603 信号、截断窗
53/603、24/30 格未舍入净负（正格仍仅样本内宽 TP）、
AI 分布 U9/D8/R21/RF21/DR14/UNK27 不变、AI 工件 SHA 钉
更新为新引擎/研究文件、HUMAN_LABEL 0/100 不变。负结论
未改，不证明盈利。

## 测试与冻结

- 新增 validation/test_round34_p3_fixes.py 共 32 测试，
  逐项覆盖 P3-a..P3-f。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  850 passed in 669.08s, exit 0（基线 818+32）。
- 重冻结 55 文件，manifest SHA256
  86aa6b551ba452d6caf714b0c776252f65b974950f3807f089ec2a839c9cb659，
  _drift()={}，evaluator EXPECTED_MANIFEST_SHA256 与
  registry/matrix 同步（取代 725fda49）。
- 密钥/隔离扫描：本轮 diff 无 token/密钥/密码、无券商/
  下单接线、无 V2 接入（仅既有 systemd 冻结文件名上下文）。

## 诚实状态（不变）

holdout 1/13 未看表现、fetch 未跑、禁用 holdout 调参；
滑点 REAL/PAPER_DEMO n=0 INSUFFICIENT_DATA（研究滑点为
假设值）；P8 BLOCKED_HUMAN 0/100，AI/Claude 标签均非
人工真值，过程级盲性 NOT VERIFIED，ChatGPT 盲标待 frank
转发未伪造；真实环境五项 NOT VERIFIED；十二层 PASS 6 /
PARTIAL 6 / FAIL 0；NOT DEPLOYABLE，待独立审计。
