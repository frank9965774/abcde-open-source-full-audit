# Round89 残余 Register（2027-01-02，开发侧草案待审计）

- R89-L8-1/2/3（durable 超大 int/ts_ms/inf 名义）：开发侧
  CLOSED 待独立审计（ENG da25792），不自称 PASS。
- L6 scoring / normalization 冻结面缺陷：OPEN 待 frank 解冻
  决策（A1-A8 未批），本轮零修改，manifest55 drift={}。
- ACCEPTED 组（敌意子类外部访问、畸形 now 无告警取舍等）：
  原文保留，不改写（见 ROUND88_RESIDUAL_REGISTER.md）。
- NOT VERIFIED 组：真实环境/Windows/OOM/timeout 长等待等
  原文保留；滑点 n=0；P8 人工 0/100 BLOCKED_HUMAN；
  holdout 3/13 count-only 未读。
- perf240 attempt1 调用路径失败记录保留，attempt2 PASS；
  历史 FAIL 不删。
- NOT DEPLOYABLE；研究状态不变。
