# Round51 独立审计 + 交叉复核报告（与开发独立）

日期：2026-12-31。审计对象：开发提交 1cbb417，预注册
7e30f5e（父提交 dd50d6d Round50 审计 PASS 有条件，单文件
提交在先；1cbb417 父提交即 7e30f5e），预注册 SHA256
b41e69864553b161410db13f84b5a1226c979e356787fa8297e32339f
799b9d0 与工作树/提交内文件逐字一致；Round50 OOS 预注册
75823c90 未改。审计在隔离 worktree（/tmp/r51audit、
/tmp/r51rerun，均 detached 于 1cbb417）复跑，不轻信开发
报告数字：攻击探针与 RALLY 复算均为审计自写脚本。
隔离：未连接 V2/V3.6/券商/订单/网络；holdout 2/13 只按
开发报告计数（审计未读、未打开任何 holdout 数据文件，
真实 13/13 未执行）；P8 人工标签 0/100；真实滑点 n=0；
四脏文件原状未碰未提交（sha256 aa4d9b8d…/922257c4…/
f1e42cb0…/e0a81d13…，与开发报告一致）。
注：审计期间主树出现并发未提交修改（corecap/round51.py
等），审计结论严格钉在提交 1cbb417，探针/复算/复跑均在
隔离 worktree 对该提交执行，主树并发修改不在审计范围、
未触碰。

## 结论

**PASS（Round51 范围）。无 P0/P1/P2。Round50 审计 P2
（OOS 一次性门 API 绕过）CLOSED，P3×5 逐项 CLOSED。
新增 P3×3 披露（见 §5），均不阻断。**
P2 复审通过仅解除"复审前禁止真实 13/13"的门禁条件；
真实评估仍须 holdout 凑满 13 个完整日 + 显式确认 +
默认路径一次性执行，本轮未执行、不得提前执行。
策略期望仍未证明，**NOT DEPLOYABLE**。

## 1. OOS 一次性门攻击探针（自写，189/189 通过）

探针以持 token 计算计数器包裹内部计算函数，全部拒绝
路径断言计算次数为零、无 claim/result 文件产生；真实
CLAIM.json/results.json 全程不存在，真实目录始终只有
PREREGISTRATION.md。

- evaluate 重复：合成模式成功后同路径重复启动 REFUSED、
  计算计数不变；预置 claim 或预置 result 均 REFUSED。
- 换 path/None：真实模式 None/任意替代路径/真实目录内
  其他文件名一律 REFUSED；真实默认路径 + 合成日期、
  symbol=None/"SYNTHETIC"/小写 "nvda"、缺确认均 REFUSED
  （未占 claim）。相对路径解析后等于默认路径被接受，
  属等价路径，非绕过。
- evaluate_days 绕：公开名调用抛 PermissionError；内部
  函数无 token/错 token/None token 均抛 PermissionError；
  group_signals 纯过滤、sep==5.5799 归 H1 档正确。
- 原子 claim 并发/崩溃/写失败：8 线程同路径并发恰
  1 EVALUATED + 7 REFUSED、计算恰 1 次；计算抛
  RuntimeError 返回 CLAIMED_COMPUTE_FAILED、claim 保留、
  claim_status=CLAIMED_NO_RESULT、重复 REFUSED 计算不变；
  KeyboardInterrupt 向上传播但 claim 保留、重复 REFUSED
  （fail-closed）；计算期间 result 被抢先创建致 O_EXCL
  写失败返回 CLAIMED_RESULT_WRITE_FAILED、重复 REFUSED；
  claim 目录 fsync 失败 REFUSED、计算为零、claim 残留
  使重复 REFUSED；claim 目录不存在/父路径为文件在计算
  前 REFUSED。
- 合成污染：合成须 synthetic=True+symbol="SYNTHETIC"+
  2099 工作日+非默认路径；合成指向真实目录、经 `..`
  穿越、经符号链接进入真实目录均 REFUSED 且无文件产生；
  合成用真实日期、真实模式用 2099 日期、标的互换均
  REFUSED；合成成功后 claim/result 均标注 SYNTHETIC，
  真实 claim_status 仍 NO_CLAIM。合成换路径可再次评估，
  系设计内（标注隔离，永不触碰真实 claim/result）。
- 日期/数据校验：99999900、20261242、20990230、周末、
  重复、倒序、<=20261228、非 8 位、非 str 日期拒绝；
  >390 根拒整批（含第 14 天超限）、379 根不完整不计入、
  380 根完整接受、不完整日交错时跳过且 eval_days 只含
  前 13 完整日、第 14 天内容不窥看（垃圾 bar 不影响
  评估，与预注册一致）；bar 时间戳非分钟对齐/重复/倒序/
  ET 日期不符/09:29 盘前/16:00 盘后拒绝，OHLC
  NaN/inf/0/负/high<close/low>open、volume 负/NaN/bool、
  start_ms float/bool、dict 型 bar 拒绝；整日复制重贴
  时间戳拒绝，仅 volume 不同而 OHLC 相同的复制亦拒绝
  （内容哈希不含 volume，更严格）；2099 年 3 月 DST 周
  合成评估正常；预注册篡改、确认 token 错误、畸形
  days 输入均 REFUSED 计算为零。
- 舍入判定：展示同为 0.00 而 raw 0.00499>0.0049 且
  PF raw 1.00004（展示 1.0）判 SUPPORTED；PF raw
  0.99996（展示 1.0）判 NOT_SUPPORTED；期望 raw 微负
  判 NOT；n=99 判 INSUFFICIENT；PF null 且期望>0 判
  SUPPORTED。verdict 只比较 raw，成立。
- claim_status：NO_CLAIM/EVALUATED/CLAIMED_NO_RESULT/
  RESULT_WITHOUT_CLAIM/INVALID 五态实测正确，只读。

## 2. P3 五项逐项复核（修代码，非文字）

- P3-a LOCO：审计自写 Spearman（并列平均秩）+ 剩余
  分量直接求和舍入 9 位复算，without-sep 训练 -0.0702、
  验证 -0.0921，distinct 43/22，与 results 逐字一致；
  其余分量 LOCO 亦全对。旧 -0.0716/-0.1069 作废属实。
  结论不变：去 sep 项排序转负，S2 排序靠 sep 一项。
- P3-b 段首：自数 stream 段首，训练 96=87(i>=29)+9
  排除、验证 26=25+1，与代码计数一致；峰值统计 scope
  标注仅 i>=29。
- P3-c sep 分档：sep=8.0 归 (5.5799,8] 档（index 3）、
  8.0001 归 (8,inf)、5.5799 归 <= 档，标签
  [0,1)/[1,2.87)/[2.87,5.5799]/(5.5799,8]/(8,inf)
  与预注册一致，边界单测锁定。
- P3-d OOS 输入校验：见 §1，代码实现且攻击实测通过。
- P3-e 传递导入：evidence.py 三处改函数内懒导入
  （diff 核对）；子进程实测 import round51+round50_oos+
  round50_core 后 execution.paper/market_data.feed/
  monitoring.health/socket/requests/urllib/subprocess
  均未加载；AST 闭包与 results import_closure 一致，
  banned 为空。滞回 reversal_confirm_bars=5 与
  regime/recognition.py 默认值核对一致。

## 3. RALLY_FADE 数字独立复算（202 项对照，零失败）

审计自写聚合（信号/模拟沿用冻结实现，聚合独立）对照
experiments/round51/results.json：RF_trade/RF_signal/
RF_low × 双切分的 n/期望/PF/净额/胜率、去最佳日、
去最佳两日、留一日 min/max、留一逐周 min/max、成本
网格 0/2/3/5/10/20bp、费用翻倍、盈亏平衡滑点、去
最佳 1/3/5 笔、TP 笔数、非 TP 期望、时段分档合计、
标签延迟 0/1/3/5 敏感性，全部在舍入容差内一致。
关键数字确认：RF 训练 98 笔 +2.39、验证 29 笔 +3.63，
去最佳日 +1.17/-0.96（验证翻负）、3bp 转负
（-1.60/-0.35）、费用翻倍转负（-1.81/-0.57）、盈亏
平衡 2.599/2.911bp、去最佳 5 笔转负、标签延迟 1 根
训练翻负（-0.48）；RF_trade 与 RF_signal 逐笔相同；
RF_low 训练 63 笔 +4.31、验证 20 笔 +14.82，去最佳日
仍正（+2.15/+9.04）但最佳日占比约半、样本极小。
结论与开发一致：RF 集中、成本脆弱、标签时点敏感；
RF_low 只是假设生成、选择偏差明确，不是证据。

## 4. H1–H4 冻结与复现/隔离/测试

- H1–H4：预注册 §4 冻结定义（RF_low、完整 holdout 日
  第 14–26 个、n>=100、独立 claim/result、未舍入判定、
  四项全报失败即放弃）SHA 钉在 b41e6986；提交内无
  experiments/round51_oos/ 评估器、未评估、未查看该
  窗口数据，results h1_h4_future 与预注册一致。
- 复跑：隔离 worktree 内 corecap.round51 与
  corecap.round50_core 各两次运行逐字节一致且与提交内
  results 一致（SHA 95a43fc8…/8ed3cc05…）。
- manifest：自算 55 文件哈希（评估器常量归一化）drift
  ={}，manifest SHA f77b7b1c… 与预期一致；本轮 diff
  未触碰 regime/indicators/signal_engine/market_data/
  execution/monitoring/validation 冻结区；diff 密钥
  扫描无凭证（仅门禁 token 变量名）。
- 测试：定向 69 passed（18.28s）；隔离 worktree 全量
  tests+validation 1152 passed in 984.13s，退出码 0
  （与开发 1152 一致，耗时长因审计并行复跑争用 CPU；
  全量测试在 worktree 内改写 CSV 行尾的已知副作用未
  影响主树）。

## 5. 新增 P3 披露（不阻断）

- P3-1 信任模型边界：模块私有 token 可经 import 内省
  取得、默认路径常量可被 monkeypatch——Python 无真
  私有，属预注册明示的"代码所有者不在防护范围"；
  防护对象是公开 API 误用/绕过，不得声称绝对不可绕过
  （开发报告已明示，审计确认口径无夸大）。
- P3-2 OOS 评估器无 NYSE 节假日日历：日期校验只有
  合法日历日+工作日，节假日日期配伪造完整 bar 在
  日期层不被拒（预注册规格即如此）；真实 13/13 时
  完整日认定依赖采集侧日历，评估前应交叉核对。
- P3-3 预注册 §3 时段档界文字算术误差：索引 90/150/
  210/270 对应 11:00/12:00/13:00/14:00 ET，预注册
  写 11:05/12:05/13:05/14:05；冻结的是索引分档，
  代码标签正确，数字不受影响，后续预注册勿沿用。

## 6. 状态与下一步

holdout 2/13 只计数未评估；真实 13/13 未执行（P2
复审已过，仍须凑满 13 完整日后按 640f79a 一次性
评估）；RF_low H1–H4 只在第 14–26 完整日窗口一次性
评估、评估器待建；P8 0/100 BLOCKED_HUMAN；真实滑点
n=0；真实环境 NOT VERIFIED；十二层 PASS6/PARTIAL6/
FAIL0 不变。**NOT DEPLOYABLE。** Raw 待主协调上传，
本审计未自行上传。
