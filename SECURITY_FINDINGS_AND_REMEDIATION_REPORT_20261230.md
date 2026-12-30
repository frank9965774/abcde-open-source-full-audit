# 安全发现与整改报告（2026-12-30 第25轮，开发方）

范围：提前收盘/完整性/holdout 推进、时间戳时区、缺失/重复
分钟、异常行情连续性、样本隔离、未来泄漏、参数污染、盲测
泄漏。自写探针攻击（/tmp 临时脚本，未入仓）+ 代码审计。
NOT DEPLOYABLE；真实环境五项 NOT VERIFIED 未执行；不自称
审计 PASS。

## 发现与整改

### F1（保留 P3，第24轮复审 fdf618d）fetch 层纯形状判定 — 已修复待复审
- 现象：`fetch_holdout.is_complete_day` 提前收盘日 390 根、
  普通日 210 根、假日/周末/无效日期/超日历 390 根全部返回
  True（本轮修复前探针实测）；`main` 磁盘重数同理，
  DATA_MANIFEST.holdout_days_accumulated 可计错形状文件。
  同类面：`sigpurify_p1_fixes.holdout_status` 计数纯形状
  （本轮 grep/审计新发现）。
- 影响：不推进 ≥13 门（门权威 evaluator，integrity 独立
  重算），fail-safe；副作用为错形状文件落盘后正确形状 fetch
  被 already-accumulated 跳过，损失积累日；计数面误导。
- 根因：NYSE 日历表在 evaluator，evaluator import fetch，
  fetch 无法复用（循环 import）。
- 整改：日历表移至 fetch_holdout 单一数据源，evaluator/
  integrity 改 import；is_complete_day 日期-形状校验；
  main 重数与 sigpurify 计数改用同一校验；旧测试断言
  （20261231 早期形状=完整）改正；+7 回归测试三面一致。
- 修复后探针：上述全部 False，提前 210/211、普通 390 True。

### 其余攻击面：无新发现
- evaluator：提前390/普通210/假日/周末/未来日拒；
  high<low、NaN、负价、常数退化、空 volume 拒；time_key
  +1h 时区错位、重复分钟拒（每根 time_key 与 time_et 对齐
  + 60000ms 连续校验）。
- fetch/integrity 标签：缺口/重复/乱序拒。
- 滑点：无时区、因果序破坏、交叉报价、NaN/bool/负值、
  缺订单ID 拒；post-cutoff 记录 guard 拒（未来泄漏面）。
- 参数污染：冻结 manifest drift 门实测有效（改冻结文件未
  重冻结时 evaluator BLOCKED_PROTOCOL_DRIFT，5 测试失败
  如预期；重冻结后 drift={}）；protocol SHA 未变
  63c2c25d…。
- 盲测泄漏：P8 包 100 条标签全空、无答案字段、anchor/SHA
  一致（见 P8_BLIND_LABEL_STATUS_20261230.md）。
- 样本隔离：holdout 只读 fetch 只取标签不看表现；0/13。

## 残余（披露，未根治）
- integrity complete_counted 仅标签口径（P3 已注明关闭，
  evaluator 门权威）。
- 退化/合成序列启发式非来源认证（varied synthetic 仍为
  已披露残余）。
- 真实环境五项（设备节点/真实竞态/Windows/VM/断电等）
  NOT VERIFIED，未执行，需 frank 单独批准。
- 本轮修复待独立复审确认 F1 关闭。
