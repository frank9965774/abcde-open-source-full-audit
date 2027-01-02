# L1-L12 PARTIAL/NOT VERIFIED 台账（Round88 并行登记，2027-01-02）

口径：CLOSED=审计确认关闭；OPEN=未处置/待决策；ACCEPTED=已知残余接受
（非关闭）；NOT VERIFIED=未验证（不写 PASS）。本台账只登记，不改状态
文字假装关闭。基线 HEAD=12d6263（Round87 Raw 回填，审计 PASS conditional
0ffe497）。十二层总状态承既有矩阵：PASS6（L2/L3/L7/L9/L10/L12）/
PARTIAL6（L1/L4/L5/L6/L8/L11）/FAIL0，NOT DEPLOYABLE。
证据 SHA 为本轮实测或登记文件 SHA；复现=只读命令/探针路径。

| 编号 | 层/项 | 责任 | 位置 | 复现/验收 | 结果/证据 | 状态 |
|---|---|---|---|---|---|---|
| LED-L1-01 | L1 真实实时源未接入本项目，仅历史快照验证 | 开发 | market_data/，docs/L1_L12_ACCEPTANCE_MATRIX.md | 接真实源+完整日采集验收（另行授权） | 矩阵登记 PARTIAL | OPEN |
| LED-L2-01 | L2 normalization 敌意对象未硬化 6 项（isinstance 伪造/getattr property/float-int-str 子类/repr 敌意/无字段快照/序列迭代） | frank 审批后开发 | market_data/normalization.py（manifest55 冻结，SHA c33475de17b05a50d5ca1b58f13473324bcd1109e7b4273e2482b99c0fc7d55e） | ROUND84_NORMALIZATION_UNFREEZE_DECISION.md（SHA 1af123107af35d4f6758d3a3fffbba3dc01621d3526684b927d29e2e3839c07d）+ROUND85 补充（13e9916761d44c167567e57ec2eeee556b49d4c2cfba2641724ec1f136abb9e7）；逐项只读审查推断、未跑敌意探针 | 正常路径无缺陷证据，P3 防御纵深 | OPEN（逐项 NOT VERIFIED） |
| LED-L4-01 | L4 regime 阈值未样本外验证；P8 人工 0/100 | frank 人工标注 | regime/，validation/p8_label_pack.json（789ef2f5...） | frank 标满 100 后算一致率/准确率 | AI 间 agree61 kappa0.5222 非人工真值 | OPEN / BLOCKED_HUMAN |
| LED-L5-01 | L5 策略样本外无正期望；RF_low 冻结失败基线、KDJ 金叉退役方向预测、rv20 仅振幅研究 | 研究 | strategies/，experiments/REGISTRY.md | 预注册 OOS（未授权不跑 holdout） | 负结论保留 | OPEN（NOT VALIDATED） |
| LED-L6-01 | L6 scoring 畸形输入 fail-open：fresh="false" 得 85 分 decide approved=True；side=HOLD/buy/None 按 SELL；regime=[] TypeError 穿透；rsi14 域外奖励分 | frank 解冻决策后开发 | signal_engine/scoring.py（冻结，SHA d6611f599a0b28ee5670687945ebea32f735952f3194236856d9de85bef112ea）+engine.py（531d24084255c8f6dc17208cbdcd8dc3e2e3d6468bbc87c6bb38ce45aacea3ef） | experiments/round87/baseline_probe.log（Round87 登记）；正常调用面无正确性缺陷证据，P3 防御纵深 | ROUND87_RESIDUAL_REGISTER.md（a265b79b1331b59a226072d2465ad2e12908da0209ef3571722e0e30121ab5cd）登记 | OPEN（冻结只读审计确认零修改） |
| LED-L6-02 | L6 已知逆选择，保留基准不改 | 研究 | signal_engine/scoring.py | 样本外验证（未授权） | 矩阵登记 PARTIAL | ACCEPTED |
| LED-L8-01 | L8 纸面执行无券商接线（隔离要求）；跨进程幂等已测 | 开发（隔离内） | execution/ | 真实券商接线不在本系统授权内 | 矩阵登记 PARTIAL | OPEN（隔离内不关闭） |
| LED-L11-01 | L11 health 畸形配置（max_age=inf fail-open 等） | 开发/审计 | monitoring/health.py | Round87 定向58+回归72，审计确认 | 审计 0ffe497 确认 | CLOSED |
| LED-L11-02 | L11 真实时间常驻/VM 恢复未验证；AUD87-P3-1 超大 int 10**400 OverflowError 穿透、AUD87-P3-2 畸形 now 毒化 _alerted | Round88 开发 | monitoring/health.py（本子Agent未改） | 审计报告具名探针；真实常驻需时间证据 | Round88 候选 | OPEN / NOT VERIFIED |
| LED-GEN-01 | holdout 3/13 count-only，未读未解封 | frank 授权 | validation/holdout_guard.py 等冻结面 | 解封须授权+预注册+审计 | 计数不变 | OPEN |
| LED-GEN-02 | 真实滑点 n=0（REAL/PAPER_DEMO 双池） | 数据采集 | validation/slippage_calibration_results.json | n>=100 且 >=30/侧才校准 | INSUFFICIENT_DATA | NOT VERIFIED |
| LED-GEN-03 | Round87 残余 ACCEPTED 组（敌意子类外部访问、丢弃 tick 不校验 completed、nonce 伪造/shell -c 误拒等、L11 未扩大范围 5 项） | 开发 | ROUND87_RESIDUAL_REGISTER.md 第 8/9/11/19 项+新增登记 | 后续轮次具名推进 | 原文保留 | ACCEPTED |
| LED-GEN-04 | NOT VERIFIED 组：AUD79M 18 项仓内无全文、Windows 真实路径、exit3 真实 internal error、OOM 真实 SIGKILL、timeout=86400 长等待、更大簿/生产负载性能、Enum 敌意元类 | 开发/审计 | ROUND87_RESIDUAL_REGISTER.md 第 12-18 项 | 真实环境证据，禁止模拟冒充 | 原文保留 | NOT VERIFIED |
| LED-GEN-05 | 冻结清单 manifest55 f77b7b1c drift={}；normalization+scoring 零 diff（Round87 审计复算） | frank 审批 | validation/FROZEN_SHA256.json | 解冻任一文件须重生成 manifest+更新钉住断言+drift 单项审计 | 本轮未改冻结文件 | OPEN（依赖审批） |

## L6 scoring 与 normalization 冻结只读审计（本轮）
- 两文件当前 SHA 与 manifest55 登记一致（scoring d6611f59...、
  normalization c33475de...，本轮 sha256sum 实测）；本轮零修改。
- 共同点：均为冻结面畸形/敌意输入防御纵深 P3，正常调用面无正确性
  缺陷证据；不同点：scoring 有基线探针实测 fail-open（fresh="false"
  approved=True），normalization 6 项为只读审查推断 NOT VERIFIED。
- 独立修复方案（待审批后单轮执行，不混轮）：预注册+characterization
  钉正常路径逐值->敌意/畸形探针基线红->最小硬化（真实类型/exact 校验/
  fail-closed 结构化拒绝）->相关层回归+全量->manifest 重生成 drift
  单项证明->独立审计；回滚=弃分支/revert 恢复旧 manifest。
