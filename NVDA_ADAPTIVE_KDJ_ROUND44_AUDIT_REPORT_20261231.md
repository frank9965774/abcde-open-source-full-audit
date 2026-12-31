# 第44轮独立审计报告（2026-12-31，北京时间）

审计对象：开发 commit 3a3dd17，基线 97fcb15（第43轮
审计 PASS a9d7f1d，开发 7e26649，970 passed，manifest55
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c）；
审计时主树 HEAD=2c08651（第44轮开发 Raw 回填），无并发
前进。只读审计+写本报告，未改主树代码；不接入/修改 V2、
四版本、formal executor、supervisor、systemd、正式 DB；
不连券商、不下单、不付费、不调参。四脏文件未碰、sha256
一致：ALL.txt aa4d9b8d…、ROUND41_REAUDIT 922257c4…、
BOOTSTRAP f1e42cb0…、docs/label_replacement_record.md
e0a81d13…。

## 结论：PASS（第44轮范围）

无 P0/P1/P2。第43轮审计新增 P3（披露级）已关闭。
新增 P3 一项（披露过标，fail-closed，见下）。
NOT DEPLOYABLE 不变；不证明策略盈利，不解除闸门。
代码安全 / 策略 / 真实环境 / 部署四分：代码安全本轮
PASS；策略负结果+预注册 only；真实环境五项
NOT VERIFIED；部署 NOT DEPLOYABLE。

## 自写探针（16 项，两隔离 worktree 同一探针）

修复前 @97fcb15 **9/16**、修复后 @3a3dd17 **16/16**。
修复前失败：零行 hostile-get / hostile-__eq__ 键 /
__class__ 伪装 dict / 敌意 __iter__ / 畸形 today 均未标
fetched_malformed（与第43轮审计 P3 一致），int 键与
超大 fetched 未标。修复后全部标 malformed 且 counted
不变；正常 dict / 自定义 Mapping / LenStr 键 / None /
空 dict 不误标，正常 fetched 摘要不变，有行 hostile
仍标且 counted 与 fetched=None 一致。补充核对：入口
预检 get(CUTOFF) 返回值丢弃、键扫描上限 4096，合法
per-day fetched 不受影响。

残余（开发已披露，定级恰当）：get 仅对其他日期戳抛错
且键全为真实 str 时，零行不检出，有行靠逐行 get 捕获；
无放行风险。__getattr__ 兜底 / TOCTOU 明文接受残余
不变（第43轮口径）。

## 策略样本外预注册核对

experiments/ROUND44_OOS_PREREGISTRATION_20261231.md 在
holdout 1/13 未达门、未看内容时冻结：主指标扣费+实测
滑点净期望、滑点 n=0 只能 INSUFFICIENT_DATA、去重/
单仓 round41 规则、Regime 六类分层、失败样本全保留、
禁 holdout 调参/挑格/插值。未调参、未删失败样本、
未放宽。预注册不构成策略有效证据。

## 全量回归（独立重跑）

隔离 worktree @3a3dd17，主仓 .venv 运行
`pytest tests validation -q`：**980 passed in 799.75s，
exit 0**，与开发声称 980（970+10）一致；新增
tests/test_round44_zero_row_fetched.py 10 个 test 函数，
定向 round44+43+42+41 开发复跑 40 passed。

## Manifest 独立重算

隔离 worktree 独立 build_manifest()：55 文件，
freeze_round round43_p3_spoof_getattr_fetched（本轮未触
冻结文件，holdout_integrity 不在 55 内），重建与落盘
逐字节一致，SHA256
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
drift={}；registry/matrix 本轮只写短 SHA，历史 SHA
恰好一次锁定未破坏。git diff 97fcb15..3a3dd17 共 9 文件
304+/0-，扫描无密钥/token/.env、无 TODO/FIXME、无
网络/子进程/eval/exec 新增，无 V2/formal/supervisor/
systemd/正式 DB 文件，无信号/参数逻辑变更。

## 新增 P3（不阻断本轮 PASS）

- P3-a（披露过标，fail-closed）：入口键扫描使 int 键、
  >4096 键的 fetched 由此前静默忽略变为标
  fetched_malformed。合法 fetched 为真实 str 日期戳
  per-day 映射，不受影响；仅披露口径变严，计数/门
  不变。建议下轮在披露口径中明文注明 int 键/超上限
  亦标 malformed，或评估是否需兼容 int 键调用方
  （当前仓内无此调用方证据）。

## 状态口径

holdout 1/13 只计数未看未 fetch；滑点双池 n=0
INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100；真实环境
五项 NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 / FAIL 0；
策略负结果不变，测试 PASS 非盈利；**NOT DEPLOYABLE**。

## 下一轮建议

Round45：处理 P3-a 披露口径注明（或兼容评估）；
holdout 自然积累、P8 等 frank、滑点等真实样本，
均不自动推进部署。
